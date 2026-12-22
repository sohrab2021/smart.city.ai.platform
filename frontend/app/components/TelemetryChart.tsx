"use client";
import { useEffect, useMemo, useState } from "react";
type Sensor={id:number;asset_id:number;code:string;name:string;unit:string};
type Observation={id:number;sensor_id:number;observed_at:string;value:number;unit:string;quality:string;source:string;entered_by:string|null;is_simulated:boolean};
const API=process.env.NEXT_PUBLIC_API_BASE_URL||"http://localhost:8000";
const periods=[{days:1,label:"۲۴ ساعت"},{days:7,label:"۷ روز"},{days:30,label:"۳۰ روز"}];

export default function TelemetryChart(){
 const [sensors,setSensors]=useState<Sensor[]>([]);
 const [sensorId,setSensorId]=useState("");
 const [days,setDays]=useState(7);
 const [rows,setRows]=useState<Observation[]>([]);
 const [loading,setLoading]=useState(false);
 const [error,setError]=useState("");
 useEffect(()=>{fetch(API+"/api/v1/sensors",{cache:"no-store"}).then(r=>{if(!r.ok)throw new Error("دریافت حسگرها ناموفق بود");return r.json();}).then((items:Sensor[])=>{setSensors(items);if(items.length)setSensorId(String(items[0].id));}).catch(e=>setError(e instanceof Error?e.message:"خطا"));},[]);
 useEffect(()=>{
  if(!sensorId)return;
  let active=true;setLoading(true);setError("");
  const end=new Date();const start=new Date(end.getTime()-days*86400000);
  const query=new URLSearchParams({sensor_id:sensorId,start_at:start.toISOString(),end_at:end.toISOString(),limit:"1000"});
  fetch(API+"/api/v1/observations?"+query.toString(),{cache:"no-store"})
   .then(r=>{if(!r.ok)throw new Error("دریافت تاریخچه ناموفق بود");return r.json();})
   .then((items:Observation[])=>{if(active)setRows(items);})
   .catch(e=>{if(active)setError(e instanceof Error?e.message:"خطا");})
   .finally(()=>{if(active)setLoading(false);});
  return()=>{active=false;};
 },[sensorId,days]);
 const points=useMemo(()=>{
  if(!rows.length)return [];
  const values=rows.map(r=>r.value);const min=Math.min(...values);const max=Math.max(...values);const spread=max-min||Math.max(Math.abs(max)*.08,1);
  return rows.map((r,i)=>({x:48+(rows.length===1?0:i*664/(rows.length-1)),y:18+(max-r.value+spread*.08)/(spread*1.16)*190,row:r}));
 },[rows]);
 const selected=sensors.find(s=>String(s.id)===sensorId);
 const path=points.map(p=>p.x+","+p.y).join(" ");
 return <div className="history-wrap">
  <div className="history-controls"><label>حسگر<select value={sensorId} onChange={e=>setSensorId(e.target.value)}><option value="">انتخاب حسگر</option>{sensors.map(s=><option key={s.id} value={s.id}>{s.name} · {s.code}</option>)}</select></label><div className="periods">{periods.map(p=><button type="button" key={p.days} className={days===p.days?"selected":""} onClick={()=>setDays(p.days)}>{p.label}</button>)}</div></div>
  {!sensorId?<div className="chart-empty">برای مشاهده نمودار، ابتدا یک حسگر تعریف کنید.</div>:loading?<div className="chart-empty">در حال دریافت تاریخچه…</div>:error?<div className="chart-empty">{error}</div>:!rows.length?<div className="chart-empty">در این بازه داده‌ای برای این حسگر ثبت نشده است.</div>:<>
   <div className="chart-summary"><div><small>آخرین مقدار</small><strong>{rows[rows.length-1].value.toLocaleString("fa-IR")} <small>{selected?.unit}</small></strong></div><div><small>تعداد نمونه</small><strong>{rows.length.toLocaleString("fa-IR")}</strong></div><div><small>وضعیت داده</small><strong>{rows.every(r=>r.is_simulated)?"آزمایشی":rows.some(r=>r.is_simulated)?"ترکیبی":rows.some(r=>r.entered_by)?"ثبت اپراتور":"ورودی یکپارچه‌سازی"}</strong></div></div>
   <div className="chart-svg-wrap"><svg viewBox="0 0 760 250" role="img" aria-label="نمودار تاریخی مقادیر حسگر"><line x1="48" y1="18" x2="48" y2="208" className="chart-axis"/><line x1="48" y1="208" x2="712" y2="208" className="chart-axis"/>{[0,1,2,3].map(i=><line key={i} x1="48" y1={28+i*58} x2="712" y2={28+i*58} className="chart-grid"/>)}{points.length>1&&<polyline points={path} className="chart-line"/>}{points.map(p=><circle key={p.row.id} cx={p.x} cy={p.y} r="3.5" className={p.row.is_simulated?"chart-dot simulated-dot":"chart-dot"}><title>{p.row.value} {p.row.unit} · {new Date(p.row.observed_at).toLocaleString("fa-IR")}</title></circle>)}</svg></div>
   <div className="chart-foot"><span>{new Date(rows[0].observed_at).toLocaleString("fa-IR")}</span><span>{new Date(rows[rows.length-1].observed_at).toLocaleString("fa-IR")}</span></div>
  </>}
 </div>;
}
