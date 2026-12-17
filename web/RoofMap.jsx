import React,{useEffect,useRef,useState} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
const base={color:'#285c39',weight:1,fillColor:'#80a95a',fillOpacity:.33};
const highlighted={color:'#a26a18',weight:3,fillColor:'#e6bc54',fillOpacity:.72};
export default function RoofMap({onSelect,selectedId=null}){
 const ref=useRef(null),callback=useRef(onSelect),selectedRef=useRef(selectedId),layerRef=useRef(null);
 const [error,setError]=useState(''),[count,setCount]=useState(null);
 callback.current=onSelect;
 selectedRef.current=selectedId;
 useEffect(()=>{
  const map=L.map(ref.current,{zoomAnimation:false,fadeAnimation:false,markerZoomAnimation:false}).setView([12.9345,77.6066],16);
  const controller=new AbortController();
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors',maxZoom:19}).addTo(map);
  fetch('/api/buildings',{signal:controller.signal}).then(r=>{if(!r.ok)throw Error('Building data unavailable');return r.json()}).then(data=>{if(controller.signal.aborted)return;
    const layer=L.geoJSON(data,{style:f=>String(f.properties.building_id)===selectedRef.current?highlighted:base,onEachFeature:(feature,shape)=>{
      const id=String(feature.properties.building_id);
      shape.bindTooltip(id);
      shape.on('click',()=>{layer.eachLayer(s=>s.setStyle(String(s.feature.properties.building_id)===id?highlighted:base));callback.current(id)});
    }}).addTo(map);
    layerRef.current=layer;
    if(layer.getBounds().isValid())map.fitBounds(layer.getBounds(),{animate:false});
    map.attributionControl.addAttribution('Building footprints: OpenStreetMap');
    setCount(data.features.length)
  }).catch(e=>{if(!controller.signal.aborted)setError(e.message)});
  return()=>{controller.abort();layerRef.current=null;map.stop();map.remove()};
 },[]);
 useEffect(()=>{layerRef.current?.eachLayer(s=>s.setStyle(String(s.feature.properties.building_id)===selectedId?highlighted:base))},[selectedId]);
 return <><div ref={ref} role="region" aria-label="Interactive Bengaluru rooftop map" style={{height:420,overflow:'hidden',zIndex:0}}/>{error?<p role="alert">{error}</p>:<p>{count!==null?count+' cached building footprints loaded.':'Loading cached building footprints...'}</p>}<p>Click a rooftop to select it. Background tiles need internet; cached building geometry is available locally. Use manual area as an alternative. © OpenStreetMap contributors.</p></>
}
