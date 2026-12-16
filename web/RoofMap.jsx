import React,{useEffect,useRef,useState} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
export default function RoofMap({onSelect}){
const ref=useRef(null),callback=useRef(onSelect),[error,setError]=useState('');
callback.current=onSelect;
useEffect(()=>{const map=L.map(ref.current).setView([12.9345,77.6066],16);let alive=true,selected=null;
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors',maxZoom:19}).addTo(map);
fetch('http://127.0.0.1:8000/api/buildings').then(r=>{if(!r.ok)throw Error('Building data unavailable');return r.json()}).then(data=>{if(!alive)return;const layer=L.geoJSON(data,{style:{color:'#28704d',weight:1,fillOpacity:.35},onEachFeature:(feature,shape)=>{const id=feature.properties.building_id;shape.bindTooltip(String(id));shape.on('click',()=>{if(selected)layer.resetStyle(selected);selected=shape;shape.setStyle({color:'#e8a317',weight:3,fillOpacity:.7});callback.current(String(id))})}}).addTo(map);if(layer.getBounds().isValid())map.fitBounds(layer.getBounds())}).catch(e=>{if(alive)setError(e.message)});
return()=>{alive=false;map.remove()}},[]);
return <><div ref={ref} style={{height:420,borderRadius:18,overflow:'hidden',zIndex:0}}/>{error&&<p role="alert">{error}</p>}<p>Click a rooftop to select its mapped footprint. Basemap requires internet; building geometry is cached locally.</p></>}
