import './globals.css';
import type {Metadata} from 'next';
export const metadata:Metadata={title:'Procure — Administrasi Purchase Order',description:'Prototype ekstraksi purchase order dengan OCR dan LLM'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="id"><body>{children}</body></html>}
