"use client";

const telemetry = [
  ["۱۴۰۵/۱۰/۰۱ · ۰۸:۰۰", "مخزن نمونه لتیان", "تراز آب", "۸۲.۴۱", "متر", "عادی"],
  ["۱۴۰۵/۱۰/۰۱ · ۰۸:۰۰", "ایستگاه رودک", "دبی رودخانه", "۲.۸۶", "مترمکعب/ثانیه", "عادی"],
  ["۱۴۰۵/۱۰/۰۱ · ۰۸:۰۰", "حوزه آبریز شمالی", "بارش ساعتی", "۱.۸", "میلی‌متر", "نمونه"],
  ["۱۴۰۵/۱۰/۰۱ · ۰۷:۰۰", "مخزن نمونه لتیان", "حجم ذخیره", "۵۲.۸", "میلیون مترمکعب", "نمونه"],
  ["۱۴۰۵/۱۰/۰۱ · ۰۷:۰۰", "خروجی نیروگاه", "دبی خروجی", "۱۱.۲", "مترمکعب/ثانیه", "عادی"],
];

const outlook = [
  ["امروز", "۴.۲", "۲.۱", "۸", "بارش پراکنده"],
  ["فردا", "۶.۸", "۱.۴", "۶", "نیمه‌ابری"],
  ["پس‌فردا", "۰.۰", "۰.۸", "۱۰", "صاف"],
  ["روز چهارم", "۱۲.۵", "۲.۸", "۷", "بارانی"],
  ["روز پنجم", "۳.۱", "۱.۹", "۹", "ابری"],
];

const reservoirs = [
  ["مخزن نمونه لتیان", "۸۲.۴۱", "۵۲.۸", "۶۸٪", "پایدار"],
  ["مخزن نمونه شماره ۲", "۷۴.۲۰", "۳۱.۶", "۵۴٪", "پایدار"],
  ["مخزن نمونه شماره ۳", "۶۱.۸۰", "۱۸.۲", "۴۲٪", "نیازمند پایش"],
];

const alerts = [
  ["هشدار نمونه", "افزایش بارش در بالادست", "متوسط", "نیازمند بررسی"],
  ["هشدار نمونه", "تغییر غیرعادی دبی ایستگاه", "کم", "در انتظار بررسی"],
  ["اطلاعیه نمونه", "به‌روزرسانی داده هواشناسی", "اطلاع", "ثبت‌شده"],
];

export default function DemoTables() {
  return <section className="demo-section">
    <div className="demo-heading">
      <div><p className="eyebrow">DEMO DATASET · PRESENTATION MODE</p><h2>جداول نمایشی سامانه</h2>
      <p className="demo-intro">مقادیر زیر صرفاً برای نمایش رابط کاربری و آزمایش گردش‌کار ساخته شده‌اند و داده اندازه‌گیری‌شده یا گزارش رسمی نیستند.</p></div>
      <span className="demo-badge">● داده نمونه / شبیه‌سازی‌شده</span>
    </div>
    <div className="demo-grid">
      <div className="panel demo-panel"><div className="panel-head"><div><p className="eyebrow">TELEMETRY SAMPLE</p><h2>جدول مشاهدات نمونه</h2></div></div>
        <div className="table-wrap"><table><thead><tr><th>زمان نمونه</th><th>دارایی</th><th>پارامتر</th><th>مقدار</th><th>واحد</th><th>وضعیت</th></tr></thead><tbody>
          {telemetry.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{j===5?<span className="tag simulated">{v}</span>:v}</td>)}</tr>)}
        </tbody></table></div>
      </div>
      <div className="panel demo-panel"><div className="panel-head"><div><p className="eyebrow">RESERVOIR SNAPSHOT</p><h2>وضعیت نمایشی مخازن</h2></div></div>
        <div className="table-wrap"><table><thead><tr><th>مخزن</th><th>تراز (متر)</th><th>ذخیره (میلیون م³)</th><th>درصد پرشدگی</th><th>وضعیت</th></tr></thead><tbody>
          {reservoirs.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{j===4?<span className="tag simulated">{v}</span>:v}</td>)}</tr>)}
        </tbody></table></div>
      </div>
      <div className="panel demo-panel"><div className="panel-head"><div><p className="eyebrow">WEATHER OUTLOOK</p><h2>جدول پیش‌بینی نمونه هواشناسی</h2></div></div>
        <div className="table-wrap"><table><thead><tr><th>بازه</th><th>بارش (mm)</th><th>تبخیر مرجع (mm)</th><th>رطوبت (%)</th><th>شرح</th></tr></thead><tbody>
          {outlook.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{v}</td>)}</tr>)}
        </tbody></table></div>
      </div>
      <div className="panel demo-panel"><div className="panel-head"><div><p className="eyebrow">ALERT REGISTER</p><h2>دفتر هشدارهای نمونه</h2></div></div>
        <div className="table-wrap"><table><thead><tr><th>نوع</th><th>شرح</th><th>اولویت</th><th>وضعیت</th></tr></thead><tbody>
          {alerts.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{j===3?<span className="tag simulated">{v}</span>:v}</td>)}</tr>)}
        </tbody></table></div>
      </div>
    </div>
    <p className="demo-disclaimer">تذکر: نام‌ها، تاریخ‌ها، اعداد، ترازها، حجم‌ها، بارش‌ها و هشدارهای این بخش ساختگی‌اند. برای تصمیم‌گیری عملیاتی، کنترل ایمنی یا گزارش رسمی قابل استفاده نیستند.</p>
  </section>;
}
