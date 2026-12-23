"use client";
import { useEffect, useMemo, useState } from "react";
type Sensor={id:number;code:string;name:string;unit:string};
type ForecastPoint={at:string;value:number;lower_95:number;upper_95:number};
type Forecast={method:string;confidence_level:number;sample_count:number;slope_per_hour:number;residual_rmse:number;unit:string;predictions:ForecastPoint[];simulated_data_included:boolean};
type Anomaly={observation_id:number;observed_at:string;value:number;unit:string;robust_z_score:number|null;reason:string;is_simulated:boolean};
type Anomalies={method:string;threshold:number;baseline_median:number;sample_count:number;anomaly_count:number;anomalies:Anomaly[];simulated_data_included:boolean};
const API=process.env.NEXT_PUBLIC_API_BASE_URL||"http://localhost:8000";

export default function AIInsights(){
 const [sensors,setSensors]=useState<Sensor[]>([]),[sensorId,setSensorId]=useState(""),[horizon,setHorizon]=useState(24);
 const [forecast,setForecast]=useState<Forecast|null>(null),[anomalies,setAnomalies]=useState<Anomalies|null>(null);
 const [loading,setLoading]=useState(false),[error,setError]=useState(""),[anomalyNote,setAnomalyNote]=useState("");
 useEffect(()=>{let active=true;fetch(API+"/api/v1/sensors",{cache:"no-store"}).then(r=>{if(!r.ok)throw new Error("دریافت حسگرها ناموفق بود");return r.json();}).then((items:Sensor[])=>{if(active){setSensors(items);if(items.length)setSensorId(String(items[0].id));}}).catch(e=>{if(active)setError(e instanceof Error?e.message:"خطا");});return()=>{active=false;};},[]);
 useEffect(()=>{
  if(!sensorId)return;
  let active=true;setLoading(true);setError("");setAnomalyNote("");setForecast(null);setAnomalies(null);
  const qs=new URLSearchParams({sensor_id:sensorId});
  const urls=[API+"/api/v1/analytics/forecast?"+new URLSearchParams({sensor_id:sensorId,horizon_hours:String(horizon)}),API+"/api/v1/analytics/anomalies?"+qs];
  const parse=async<T,>(url:string):Promise<T>=>{const r=await fetch(url,{cache:"no-store"});const b=await r.json();if(!r.ok)throw new Error(b.detail||"تحلیل در دسترس نیست");return b as T;};
  Promise.allSettled([parse<Forecast>(urls[0]),parse<Anomalies>(urls[1])]).then(([f,a])=>{
   if(!active)return;
   if(f.status==="fulfilled")setForecast(f.value);else setError(f.reason instanceof Error?f.reason.message:"پیش‌بینی در دسترس نیست");
   if(a.status==="fulfilled")setAnomalies(a.value);else setAnomalyNote(a.reason instanceof Error?a.reason.message:"برای ناهنجاری‌یابی داده کافی نیست.");
  }).finally(()=>{if(active)setLoading(false);});
  return()=>{active=false;};
 },[sensorId,horizon]);
 const chart=useMemo(()=>{
  if(!forecast?.predictions.length)return null;
  const ps=forecast.predictions,all=ps.flatMap(p=>[p.lower_95,p.upper_95]),min=Math.min(...all),max=Math.max(...all),span=max-min||1;
  const x=(i:number)=>48+(ps.length===1?0:i*664/(ps.length-1)),y=(v:number)=>20+(max-v+span*.06)/(span*1.12)*175;
  const upper=ps.map((p,i)=>x(i)+","+y(p.upper_95)).join(" ");
  const lower=[...ps].reverse().map((p,i)=>x(ps.length-1-i)+","+y(p.lower_95)).join(" ");
  return {band:upper+" "+lower,line:ps.map((p,i)=>x(i)+","+y(p.value)).join(" ")};
 },[forecast]);
 const selected=sensors.find(s=>String(s.id)===sensorId);
 return <div className="ai-insights">
  <div className="ai-controls"><label>حسگر مورد تحلیل<select value={sensorId} onChange={e=>setSensorId(e.target.value)}><option value="">انتخاب حسگر</option>{sensors.map(s=><option key={s.id} value={s.id}>{s.name} · {s.code}</option>)}</select></label><label>افق پیش‌بینی<select value={horizon} onChange={e=>setHorizon(Number(e.target.value))}><option value={6}>۶ ساعت</option><option value={24}>۲۴ ساعت</option><option value={72}>۷۲ ساعت</option><option value={168}>۷ روز</option></select></label></div>
  {!sensorId?<div className="chart-empty">برای تحلیل، ابتدا یک حسگر و داده تاریخی ثبت کنید.</div>:loading?<div className="chart-empty">در حال تحلیل داده‌ها…</div>:<>
   {error&&<div className="ai-inline-error">{error}</div>}
   <div className="ai-result-grid">
    <div className="ai-result"><div className="ai-result-head"><strong>پیش‌بینی روند</strong><span>بازه پیش‌بینی ۹۵٪</span></div>
     {!forecast?<p className="muted">حداقل ۵ مشاهده معتبر با زمان‌های متفاوت لازم است.</p>:<>
      <div className="ai-kpis"><div><small>شیب در ساعت</small><b>{forecast.slope_per_hour.toLocaleString("fa-IR",{maximumFractionDigits:5})} <small>{forecast.unit}/h</small></b></div><div><small>تعداد نمونه</small><b>{forecast.sample_count.toLocaleString("fa-IR")}</b></div><div><small>خطای باقیمانده</small><b>{forecast.residual_rmse.toLocaleString("fa-IR",{maximumFractionDigits:4})}</b></div></div>
      <div className="chart-svg-wrap"><svg viewBox="0 0 760 220" role="img" aria-label="پیش‌بینی روند و بازه عدم قطعیت"><line x1="48" y1="195" x2="712" y2="195" className="chart-axis"/><polygon points={chart?.band||""} className="forecast-band"/><polyline points={chart?.line||""} className="forecast-line"/></svg></div>
      <div className="ai-note">روش: روند خطی آماری · داده آزمایشی: {forecast.simulated_data_included?"شامل":"حذف"}</div>
     </>}
    </div>
    <div className="ai-result"><div className="ai-result-head"><strong>نقاط غیرعادی احتمالی</strong><span>آستانه ۳٫۵</span></div>
     {!anomalies?<p className="muted">{anomalyNote||"حداقل ۸ مشاهده معتبر لازم است."}</p>:<>
      <div className="ai-kpis"><div><small>نمونه بررسی‌شده</small><b>{anomalies.sample_count.toLocaleString("fa-IR")}</b></div><div><small>نقاط علامت‌گذاری‌شده</small><b>{anomalies.anomaly_count.toLocaleString("fa-IR")}</b></div><div><small>میانه مبنا</small><b>{anomalies.baseline_median.toLocaleString("fa-IR")} <small>{selected?.unit}</small></b></div></div>
      {anomalies.anomalies.length===0?<p className="muted">نقطه‌ای از آستانه آماری عبور نکرده است.</p>:<div className="anomaly-list">{anomalies.anomalies.slice(-5).reverse().map(a=><div className="anomaly-item" key={a.observation_id}><span className="anomaly-dot"/><div><b>{a.value.toLocaleString("fa-IR")} {a.unit}</b><small>{new Date(a.observed_at).toLocaleString("fa-IR")}</small></div><span>{a.robust_z_score===null?"جهش از مبنای ثابت":"امتیاز "+a.robust_z_score.toLocaleString("fa-IR")}</span></div>)}</div>}
      <div className="ai-note">روش: میانه و انحراف مطلق میانه · داده آزمایشی: {anomalies.simulated_data_included?"شامل":"حذف"}</div>
     </>}
    </div>
   </div>
   <p className="ai-disclaimer">فقط داده‌های دارای کیفیت «مناسب / تأییدشده» وارد تحلیل می‌شوند؛ داده‌های تازه‌ثبت‌شده با وضعیت «تأییدنشده» تا زمان بازبینی کنار گذاشته می‌شوند. این خروجی‌ها غربالگری آماری اولیه‌اند، نه پیش‌بینی هیدرولوژیک کالیبره‌شده یا تشخیص خرابی. پیش از هر اقدام، کیفیت حسگر و شرایط میدانی را بررسی کنید.</p>
  </>}
 </div>;
}
