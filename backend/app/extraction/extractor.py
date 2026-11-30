from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from time import perf_counter

from .prompts import build_prompt
from .schema import PurchaseOrderExtraction
from .validator import validate_business_rules


@dataclass(frozen=True)
class LLMSettings:
    provider: str = 'openai_compatible'
    model: str = 'gpt-6-luna'
    api_key: str | None = None
    base_url: str | None = None
    timeout_seconds: float = 120.0

    @classmethod
    def from_env(cls) -> 'LLMSettings':
        return cls(
            provider=os.getenv('LLM_PROVIDER', 'openai_compatible'),
            model=os.getenv('LLM_MODEL', 'gpt-6-luna'),
            api_key=os.getenv('LLM_API_KEY') or os.getenv('OPENAI_API_KEY'),
            base_url=os.getenv('LLM_BASE_URL') or os.getenv('OPENAI_API_BASE'),
            timeout_seconds=float(os.getenv('LLM_TIMEOUT_SECONDS', '120')),
        )


def _strict_schema(schema: dict) -> dict:
    """Make Pydantic's schema acceptable to strict JSON-schema providers."""
    schema = json.loads(json.dumps(schema))
    def visit(node: dict):
        if not isinstance(node, dict):
            return
        if node.get('type') == 'object' and 'properties' in node:
            node['additionalProperties'] = False
            node['required'] = list(node['properties'].keys())
        for value in node.values():
            if isinstance(value, dict):
                visit(value)
            elif isinstance(value, list):
                for child in value:
                    if isinstance(child, dict): visit(child)
    visit(schema)
    return schema


class LLMProvider:
    def __init__(self, settings: LLMSettings | None = None):
        self.settings = settings or LLMSettings.from_env()
        if self.settings.provider not in {'openai_compatible', 'openai'}:
            raise ValueError('LLM_PROVIDER yang didukung: openai_compatible atau openai')
        if not self.settings.api_key:
            raise RuntimeError('LLM_API_KEY atau OPENAI_API_KEY belum tersedia di environment.')
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError('Package openai belum terpasang.') from exc
        kwargs = {'api_key': self.settings.api_key, 'timeout': self.settings.timeout_seconds}
        if self.settings.base_url:
            kwargs['base_url'] = self.settings.base_url
        self.client = OpenAI(**kwargs)

    def complete_json(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=self.settings.model,
            messages=[{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
            response_format={
                'type': 'json_schema',
                'json_schema': {
                    'name': 'purchase_order_extraction',
                    'strict': True,
                    'schema': _strict_schema(PurchaseOrderExtraction.model_json_schema()),
                },
            },
            max_completion_tokens=1400,
            extra_body={'reasoning': {'effort': 'low'}},
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError('Provider mengembalikan content kosong.')
        return content


class POExtractor:
    def __init__(self, provider: LLMProvider | None = None, max_retries: int = 2):
        self.provider = provider or LLMProvider()
        self.max_retries = max_retries

    @staticmethod
    def _clean_json(text: str) -> str:
        text = text.strip()
        match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, flags=re.S | re.I)
        return match.group(1).strip() if match else text

    def extract(self, raw_ocr_text: str, prompt_version: str = 'zero_shot') -> tuple[PurchaseOrderExtraction, dict]:
        started = perf_counter()
        system, user = build_prompt(prompt_version, raw_ocr_text)
        errors: list[str] = []
        for attempt in range(self.max_retries + 1):
            try:
                content = self.provider.complete_json(system, user)
                data = json.loads(self._clean_json(content))
                extraction = PurchaseOrderExtraction.model_validate(data)
                warnings = validate_business_rules(extraction)
                return extraction, {
                    'attempts': attempt + 1,
                    'elapsed_ms': round((perf_counter() - started) * 1000),
                    'warnings': warnings,
                    'error': None,
                }
            except Exception as exc:
                errors.append(f'{type(exc).__name__}: {exc}')
                if attempt < self.max_retries:
                    user += '\nPercobaan sebelumnya gagal validasi. Ulangi dan keluarkan JSON valid sesuai schema, tanpa teks tambahan.'
        return PurchaseOrderExtraction(), {
            'attempts': self.max_retries + 1,
            'elapsed_ms': round((perf_counter() - started) * 1000),
            'warnings': [],
            'error': ' | '.join(errors),
        }
