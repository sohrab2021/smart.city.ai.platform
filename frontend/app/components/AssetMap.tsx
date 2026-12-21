"use client";
import { useEffect, useRef, useState } from "react";
import type { LayerGroup, Map as LeafletMap } from "leaflet";

type Asset = { id:number; code:string; name:string; asset_type:string; status:string; latitude?:number|null; longitude?:number|null };
const categories = [{value:"all",label:"همه"},{value:"dam",label:"سد"},{value:"reservoir",label:"مخزن"},{value:"station",label:"ایستگاه"},{value:"canal",label:"کانال"},{value:"pump_station",label:"پمپاژ"}];

export default function AssetMap({assets}:{assets:Asset[]}){
 const host=useRef<HTMLDivElement|null>(null);
 const map=useRef<LeafletMap|null>(null);
 const markers=useRef<LayerGroup|null>(null);
 const leaflet=useRef<typeof import("leaflet")|null>(null);
 const [ready,setReady]=useState(false);
 const [filter,setFilter]=useState("all");
 const located=assets.filter(a=>Number.isFinite(a.latitude)&&Number.isFinite(a.longitude));
 const visible=located.filter(a=>filter==="all"||a.asset_type===filter);

 useEffect(()=>{
  let cancelled=false;
  import("leaflet").then(L=>{
   if(cancelled||!host.current)return;
   leaflet.current=L;
   const instance=L.map(host.current,{scrollWheelZoom:true}).setView([32.4,53.7],5);
   L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(instance);
   map.current=instance;
   markers.current=L.layerGroup().addTo(instance);
   setReady(true);
  }).catch(()=>setReady(false));
  return()=>{cancelled=true;map.current?.remove();map.current=null;markers.current=null;};
 },[]);

 useEffect(()=>{
  if(!ready||!leaflet.current||!map.current||!markers.current)return;
  const L=leaflet.current;
  markers.current.clearLayers();
  visible.forEach(asset=>{
   const marker=L.circleMarker([asset.latitude as number,asset.longitude as number],{radius:8,color:"#83e0c0",weight:2,fillColor:"#0b766b",fillOpacity:.9});
   marker.bindPopup('<strong>'+escapeHtml(asset.name)+'</strong><br/>'+escapeHtml(asset.code)+'<br/>'+escapeHtml(asset.asset_type));
   marker.addTo(markers.current as LayerGroup);
  });
  if(visible.length===1)map.current.setView([visible[0].latitude as number,visible[0].longitude as number],11);
  else if(visible.length>1){const bounds=L.latLngBounds(visible.map(a=>[a.latitude as number,a.longitude as number]));map.current.fitBounds(bounds.pad(.18),{maxZoom:11});}
  else map.current.setView([32.4,53.7],5);
 },[ready,visible.length,filter,assets]);

 return <div className="gis-wrap">
  <div className="map-filters" aria-label="فیلتر نوع دارایی">{categories.map(c=><button type="button" key={c.value} className={filter===c.value?"selected":""} onClick={()=>setFilter(c.value)}>{c.label}</button>)}</div>
  <div className="map-canvas" ref={host} role="application" aria-label="نقشه تعاملی دارایی‌های مکانی"/>
  <div className="map-foot"><span>{visible.length.toLocaleString("fa-IR")} دارایی مکان‌دار از {assets.length.toLocaleString("fa-IR")} دارایی</span><span>{located.length===0?"برای نمایش روی نقشه، مختصات جغرافیایی ثبت کنید.":"نقشه پایه OpenStreetMap · مختصات WGS84"}</span></div>
 </div>;
}
function escapeHtml(value:string){return value.replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char] as string));}
