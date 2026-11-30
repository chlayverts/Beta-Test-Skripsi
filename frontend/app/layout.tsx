import './globals.css';
import type {Metadata} from 'next';
export const metadata:Metadata={title:'Sistem Ekstraksi Purchase Order — LLM & OCR',description:'Prototype fungsional skripsi untuk ekstraksi informasi purchase order menggunakan Large Language Model dan Optical Character Recognition'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="id"><body>{children}</body></html>}
