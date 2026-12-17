import React,{useState} from 'react';
export function BillScan({onApply}:{onApply:(v:number)=>void}){
 const [units,U]=useState(''),[status,S]=useState(''),[busy,B]=useState(false);
 const scan=async(file:File)=>{B(true);U('');S('Reading bill…');try{
 if(file.size>10000000)throw Error('Choose a file smaller than 10 MB.');
 let text='';
 if(file.type==='application/pdf'||file.name.toLowerCase().endsWith('.pdf')){
 const url='https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.mjs';
 const pdfjs=await import(/* @vite-ignore */ url);pdfjs.GlobalWorkerOptions.workerSrc='https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.worker.mjs';
 const doc=await pdfjs.getDocument({data:new Uint8Array(await file.arrayBuffer())}).promise;
 try{for(let i=1;i<=Math.min(doc.numPages,5);i++){const page=await doc.getPage(i);const content=await page.getTextContent();text+=content.items.map((x:any)=>x.str||'').join(' ')+' ';}}finally{await doc.destroy();}
 }else if(file.type.startsWith('image/')){
 const url='https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.esm.min.js';const lib=await import(/* @vite-ignore */ url);const worker=await lib.createWorker('eng');try{text=(await worker.recognize(file)).data.text;}finally{await worker.terminate();}
 }else throw Error('Choose a PDF or image.');
 const match=text.match(/(?:units\s*consumed|consumption\s*(?:in\s*)?(?:kwh|units)?|energy\s*consumed)\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?)/i);
 if(match){U(match[1]);S('Possible consumption found. Check it against the bill before applying.');}else S('No reliable consumption value found. Enter the billed units manually.');
 }catch(e){S('Scan unavailable: '+(e instanceof Error?e.message:'Unknown error')+'. Manual entry is available.');}finally{B(false);}};
 return <section className="sp-panel"><h2>SolarScan · Read your electricity bill</h2><p>Choose a PDF with selectable text or a clear photograph. Processing happens in your browser; scanner libraries require internet. No bill is sent to our planning API. Avoid including personal details where possible.</p><label>Choose bill <input type="file" accept="application/pdf,image/*" disabled={busy} onChange={e=>{const f=e.target.files?.[0];if(f)void scan(f);e.target.value='';}}/></label><p role="status">{status}</p><label>Confirm monthly consumption (kWh) <input type="number" min="0" max="100000" value={units} onChange={e=>U(e.target.value)}/></label><p>For bills covering more than one month, enter the monthly average. Scanned image PDFs may require a photo instead.</p><button className="sp-small-button" disabled={busy||units.trim()===''||!Number.isFinite(+units)||+units<0||+units>100000} onClick={()=>{onApply(+units);S('Applied to household 1. Review other household inputs.')}}>Apply confirmed consumption</button></section>
}
