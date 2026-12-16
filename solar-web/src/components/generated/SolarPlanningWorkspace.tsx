import rooftop from "../../rooftop"
import React, { useState } from 'react';
import { Sun, Map, LayoutDashboard, Users, Wallet, Leaf, SlidersHorizontal, ArrowUpRight, ChevronDown, Download, Check, Menu } from 'lucide-react';
type Plan={id:string,name:string,data:Record<string,any>}
const key='solarpact:workspace:v1'
const first:Plan={id:'initial',name:'Bengaluru Community',data:{}}
export const SolarPlanningWorkspace=()=>{
  const [book,update]=useState<{plans:Plan[],active:string}>(()=>{
    try{const b=JSON.parse(localStorage.getItem(key)||'null');if(b?.plans?.some((p:Plan)=>p.id===b.active))return b}catch{}
    return {plans:[first],active:first.id}
  })
  const [saved,confirm]=useState(false)
  React.useEffect(()=>{try{localStorage.setItem(key,JSON.stringify(book));confirm(true)}catch{confirm(false)}},[book])
  const current=book.plans.find(p=>p.id===book.active)!
  return <Workspace key={current.id} plan={current} saved={saved} plans={book.plans} openPlan={active=>update(b=>({...b,active}))} create={(name,data)=>{const id=String(Date.now());update(b=>({plans:[{id,name,data},...b.plans],active:id}))}} change={patch=>update(b=>({...b,plans:b.plans.map(p=>p.id===current.id?{...p,...patch}:p)}))}/>
}
function Workspace({plan,plans,saved,change,create,openPlan}:{plan:Plan,plans:Plan[],saved:boolean,change:(patch:Partial<Plan>)=>void,create:(name:string,data:Plan['data'])=>void,openPlan:(id:string)=>void}){

  const [tab, T] = useState('Home'),
    [site, S] = useState<string>(plan.data.site ?? 'Manual area'),
    [area, A] = useState<number>(plan.data.area ?? 1000),
    [usable, U] = useState<number>(plan.data.usable ?? .65),
    [density, D] = useState<number>(plan.data.density ?? 8),
    [budget, B] = useState<number>(plan.data.budget ?? 500000),
    [cost, C] = useState<number>(plan.data.cost ?? 60000),
    [tariff, F] = useState<number>(plan.data.tariff ?? 7),
    [pr, P] = useState<number>(plan.data.pr ?? .75),
    [strategy, Q] = useState<string>(plan.data.strategy ?? 'Smart'),
    [alpha, H] = useState<number>(plan.data.alpha ?? .5),
    [credit, J] = useState<number>(plan.data.credit ?? 1),
    [sub, K] = useState<number>(plan.data.sub ?? 0),
    [individual, I] = useState<number>(plan.data.individual ?? 3),
    [isub, IS] = useState<number>(plan.data.isub ?? 0),
    [maintenance, M] = useState<number>(plan.data.maintenance ?? .01),
    [target, G] = useState<number>(plan.data.target ?? 0),
    [horizon, Y] = useState<number>(plan.data.horizon ?? 10),
    [emission, E] = useState<number>(plan.data.emission ?? .727),
    [shade, SH] = useState<string>(plan.data.shade ?? 'Off'),
    [height, HT] = useState<number>(plan.data.height ?? 10),
    [neighbor, N] = useState<number>(plan.data.neighbor ?? 12),
    [loss, L] = useState<number>(plan.data.loss ?? .05),
    [self, SC] = useState<number>(plan.data.self ?? .8),
    [exportRate, ER] = useState<number>(plan.data.exportRate ?? 3),
    [exportFraction, EF] = useState<number>(plan.data.exportFraction ?? .2),
    [vnm, V] = useState<number>(plan.data.vnm ?? 1),
    [radius, R] = useState<number>(plan.data.radius ?? 100),
    [direct, DF] = useState<number>(plan.data.direct ?? .75),
    [monthly, ML] = useState<number[]>(plan.data.monthly ?? Array(12).fill(.05)),
    [priority, OP] = useState<string>(plan.data.priority ?? 'Savings first'),
    [menu, MM] = useState(false),
    [hour, setHour] = useState(12),
    [wide, setWide] = useState(false),
    [flow, setFlow] = useState(true);
  const [demand,setDemand]=useState<number[]>(plan.data.demand ?? [120, 150, 180, 200, 220, 250, 280, 300, 320, 350, 380, 400, 450, 500, 600]),
    total = demand.reduce((a, b) => a + b, 0) * 12;
  const buildings = [{
    id: 'Demo A',
    a: 420,
    x: 110,
    y: 90,
    w: 75,
    h: 44
  }, {
    id: 'Demo B',
    a: 680,
    x: 240,
    y: 62,
    w: 92,
    h: 65
  }, {
    id: 'Demo C',
    a: 310,
    x: 365,
    y: 145,
    w: 66,
    h: 48
  }, {
    id: 'Demo D',
    a: 540,
    x: 190,
    y: 220,
    w: 88,
    h: 52
  }, {
    id: 'Demo E',
    a: 250,
    x: 470,
    y: 65,
    w: 62,
    h: 43
  }];
  const footprint = site === 'Manual area' ? area : buildings.find(b => b.id === site)?.a || 0,
    max = footprint * usable / Math.max(.1, density),
    cap = Math.min(max, budget / Math.max(1, cost)),
    yieldK = 1460 * pr / .75 * (1 - (shade === 'Monthly losses' ? monthly.reduce((a, b) => a + b, 0) / 12 : shade === 'Off' ? 0 : loss)),
    gen = cap * yieldK,
    investment = Math.max(0, cap * cost - sub),
    saving = Math.min(gen, total) * tariff * credit - cap * cost * maintenance;
  const fmt = (v: number) => Math.round(v).toLocaleString('en-IN'),
    money = (v: number) => '₹' + fmt(v),
    nav = [['Overview', LayoutDashboard], ['Site assessment', Map], ['Solar & shading', Sun], ['FairShare', Users], ['Financials', Wallet], ['Optimisation', SlidersHorizontal], ['Impact', Leaf]] as const;
  const field = (label: string, value: number, set: (n: number) => void, step = 1) => <label className="block text-xs font-medium text-[#52645a]">{label}<input className="mt-1 w-full rounded-md border border-[#d8ded6] bg-white px-3 py-2 text-sm text-[#173c30]" type="number" min="0" step={step} value={value} onChange={e => set(Math.max(0, Number(e.target.value)))} /></label>;
  const select = (label: string, value: string, set: (s: string) => void, opts: string[]) => <label className="block text-xs font-medium text-[#52645a]">{label}<select className="mt-1 w-full rounded-md border border-[#d8ded6] bg-white px-3 py-2 text-sm" value={value} onChange={e => set(e.target.value)}>{opts.map(o => <option key={o}>{o}</option>)}</select></label>;
  const panel = (title: string, children: React.ReactNode) => <section className="bg-white rounded-2xl p-5"><h2 className="mb-4 text-base font-semibold text-[#173c30]">{title}</h2>{children}</section>;
  const metric = (label: string, value: string, unit: string) => <div className="border-l border-[#b9c3b6] p-4"><div className="text-xs text-[#64746a]">{label}</div><div className="mt-3 text-2xl font-semibold tracking-tight text-[#173c30]">{value}</div><div className="mt-1 text-xs text-[#64746a]">{unit}</div></div>;
  const [preview, inspectRoof] = useState(1);
  
  const [still, stopMotion] = useState(() => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const roof = buildings[preview];
  const roads = "M-15 178L620 115 M182 -10L305 340 M-10 289L640 244 M369 -10L345 143L360 323 M447 -10L459 149";
  const map = <div className="picker">
    <div className="flex items-center justify-between flex-wrap gap-2 mb-3"><span className="stamp">BENGALURU · DEMO MAP</span>{tab === 'Overview' && <button className="underline" aria-expanded={wide} onClick={() => setWide(!wide)}>{wide ? 'Restore split view' : 'Expand map'}</button>}</div>
    <div className="territory">
    <svg viewBox="0 0 600 320" role="img" aria-label="Five sample rooftops along a canal. Choose a letter to preview the roof.">
    <defs>
    <pattern id="tiles" width="14" height="10" patternUnits="userSpaceOnUse"><rect width="14" height="10" fill="#275e77" stroke="#a5dae0" /></pattern>
    <linearGradient id="water"><stop stopColor="#57b2af" /><stop offset="1" stopColor="#97d8de" /></linearGradient>
    <g id="elm"><ellipse cx="5" cy="5" rx="12" ry="10" fill="#174139" opacity=".16" /><circle r="11" fill="#609978" /><circle cx="-3" cy="-3" r="7" fill="#90bb78" /></g>
    </defs>
    <rect width="600" height="320" fill="#eae5cc" />
    <path d="M0 0H160Q61 106 130 166L0 205ZM440 142Q546 108 600 123V312L473 260Z" fill="#c2d9a1" />
    <path d="M-10 9C190 57 -60 201 166 325" fill="none" stroke="url(#water)" strokeWidth="46" />
    <path d="M-10 9C190 57 -60 201 166 325" fill="none" stroke="#ecffff" strokeWidth="2" opacity=".7" strokeDasharray="15 30" className="ripples" />
    {[[122, 12], [153, 42], [255, 6], [297, 9], [390, 32], [397, 80], [502, 8], [553, 44], [129, 193], [171, 183], [293, 169], [391, 219], [478, 279], [528, 282], [307, 282], [17, 218]].map(([x, z]) => <g key={x} transform={'translate(' + x + ' ' + z + ') rotate(-6)'}><rect width="32" height="28" fill="#cbbda5" /><rect width="32" height="24" fill="#fff6df" /><path d="M0 12H32" stroke="#dfd7c4" strokeWidth="3" /></g>)}
    {[[22, 71], [36, 92], [13, 124], [109, 56], [162, 76], [203, 102], [155, 140], [361, 65], [394, 20], [435, 102], [554, 104], [552, 183], [521, 180], [483, 160], [468, 208], [511, 215], [576, 201], [320, 232], [154, 235], [181, 246], [24, 255], [430, 294]].map(([x, z]) => <use key={x} href="#elm" x={x} y={z} />)}
    {['#d0c6ae', '#fffcf4', '#c9bdab'].map((c, i) => <path key={c} d={roads} stroke={c} strokeWidth={[21, 18, 1][i]} fill="none" strokeDasharray={i === 2 ? '6 5' : undefined} />)}
    {buildings.map((b, i) => <g key={b.id}><rect x={b.x + (12 - hour) * 5} y={b.y + 12} width={b.w} height={b.h} fill="#18363c" opacity=".24" style={{
            transition: 'x .4s'
          }} /><rect x={b.x} y={b.y} width={b.w} height={b.h} rx="3" fill="url(#tiles)" stroke={preview === i ? '#fa783d' : 'white'} strokeWidth="5" /></g>)}
    <path d="M562 29L570 5L578 29L570 24Z" fill="#103a3c" />
    </svg>
    {buildings.map((b, i) => <button key={b.id} className="pin" style={{
        left: (b.x + b.w / 2) / 6 + '%',
        top: (b.y + b.h / 2) / 3.2 + '%'
      }} aria-label={'Preview ' + b.id + ', ' + b.a + ' square metres'} aria-pressed={preview === i} onClick={() => inspectRoof(i)}>{b.id.slice(-1)}</button>)}
    </div>
    <div className="roofInfo"><div aria-live="polite"><strong key={roof.id}>{roof.id} · {roof.a} m²</strong><div>{(roof.a * usable / Math.max(.1, density)).toFixed(1)} kWp roof potential</div></div>
    <button disabled={site === roof.id} onClick={() => S(roof.id)}>{site === roof.id ? '✓ In plan' : 'Use roof ' + roof.id.slice(-1)}</button></div>
    <label className="flex items-center gap-3 my-4">Shadows <input className="min-w-0 flex-1" type="range" min="6" max="18" value={hour} onChange={e => {
        play(false);
        setHour(+e.target.value);
      }} />{String(hour).padStart(2, '0')}:00</label>
    <p className="mb-4">Current plan · {site} · {cap.toFixed(2)} kWp</p>
  </div>;
  const energyFlow = <div className="mt-4 border-t border-[#c9cfc3] pt-4"><div className="flex justify-between text-xs"><span>COMMUNITY ENERGY FLOW · SCHEMATIC</span><button disabled={still} onClick={() => setFlow(!flow)}>{still ? "Motion off" : flow ? "Pause" : "Animate"}</button></div><svg viewBox="0 0 400 130" className="w-full"><rect x="12" y="40" width="80" height="48" fill="#173c30" /><text x="52" y="68" textAnchor="middle" fill="white" fontSize="12">Solar</text>{[25, 65, 105].map((y, i) => <g key={y}><path d={`M92 64 C190 64 200 ${y} 310 ${y}`} fill="none" stroke="#e26835" strokeWidth="3" strokeDasharray="7 7" style={{
          animation: flow && !still ? "solarFlow 1.8s linear infinite" : "none"
        }} /><rect x="310" y={y - 15} width="78" height="30" fill="#dce2d8" /><text x="349" y={y + 4} textAnchor="middle" fontSize="10">Homes {i + 1}</text></g>)}</svg><style>{`@keyframes solarFlow {to {stroke-dashoffset:-28}} @media(prefers-reduced-motion:reduce){path{animation:none!important}}`}</style></div>;
  const [month, pick] = useState(3);
  const months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  const weights = [.82, .91, 1.12, 1.16, 1.03, .72, .68, .73, .85, .94, .87, .87];
  const values = weights.map(w => w * gen / weights.reduce((a, b) => a + b, 0));
  const y = values.map(v => 180 - 155 * v / Math.max(1, ...values));
  const line = y.reduce((s, v, i) => i ? s + ' C' + (50 * i - 25) + ' ' + y[i - 1] + ' ' + (50 * i - 25) + ' ' + v + ' ' + 50 * i + ' ' + v : 'M0 ' + v, '');
  const share = Math.min(100, 100 * gen / total);
  const garden = <div className="garden">
    <article className="season">
      <div className="flex justify-between items-center flex-wrap gap-2"><span className="stamp">01　/　SOLAR YIELD</span><span className="text-xs">Illustrative monthly profile</span></div>
      <div className="flex flex-wrap items-end justify-between gap-3 mt-5"><h2>A year of sunlight</h2><div className="reading"><b>{months[month]}</b>　{fmt(values[month])} <small>kWh</small></div></div>
      <div className="plot">
      <svg viewBox="0 0 550 190" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="lagoon" x2="0" y2="1"><stop stopColor="#fed078" /><stop offset=".48" stopColor="#52d9bb" stopOpacity=".75" /><stop offset="1" stopColor="#399cae" stopOpacity=".06" /></linearGradient></defs>
      {[25, 77, 129, 180].map(a => <path key={a} d={'M0 ' + a + 'h550'} stroke="#ffffff38" strokeDasharray="3 6" />)}
      <path d={line + ' L550 180H0Z'} fill="url(#lagoon)" />
      <path className="trace" d={line} stroke="#ffe2a1" strokeWidth="3" fill="none" pathLength="1" />
      </svg>
      {months.map((m, i) => <button key={m} aria-label={m + ' ' + fmt(values[i]) + ' kWh'} aria-pressed={i === month} onFocus={() => pick(i)} onMouseEnter={() => pick(i)} onClick={() => pick(i)} style={{
          left: i * 100 / 11 + '%'
        }}><i style={{
            top: y[i] / 1.9 + '%'
          }} /><span>{m}</span></button>)}
      </div>
    </article>
    <article className="village">
    <span className="stamp">02　/　COMMUNITY DEMAND</span>
    <div className="flex items-center gap-5 mt-5"><strong>{share.toFixed(1)}%<svg viewBox="0 0 150 18"><path d="M3 14Q67 -3 146 7Q100 4 42 16" fill="none" stroke="#ba4829" strokeWidth="3" strokeLinecap="round" /></svg></strong><p>of annual demand<br />across {demand.length} homes</p></div>
    <p className="text-sm mt-4">{fmt(gen)} kWh generated · {fmt(total)} kWh needed</p>
    <button onClick={() => go('FairShare')}>Explore FairShare <ArrowUpRight size={16} /></button>
    <svg className="street" viewBox="0 0 450 145" role="img" aria-label="Neighbours walking home past shared solar rooftops">
    <circle cx="345" cy="67" r="50" fill="#fff0b4" />
    <path d="M0 80Q72 33 214 96T450 61V145H0" fill="#de7151" />
    <path d="M0 100Q90 142 241 78T450 88V145H0" fill="#458780" />
    {[30, 405, 205, 64, 385].map((x, i) => <g key={x} transform={'translate(' + x + ' ' + (44 + i * 9) + ')'}><ellipse rx="18" ry="37" fill={i % 2 ? '#155255' : '#28716c'} /><path d="M0 -20V60M0 0L-11 -11M0 15L10 4" stroke="#f9cb88" fill="none" /></g>)}
    {[85, 237, 315].map((x, i) => <g key={x} transform={'translate(' + x + ' ' + (i === 1 ? 63 : 78) + ')'}><path d="M0 60V0L29 -25L58 0V60" fill="#fff2ce" /><path d="M58 0H85V60H58" fill="#dd8459" /><path d="M-6 3L29 -28H65L93 2H56L29 -20L0 5Z" fill="#173e50" /><path d="M41 -25L64 -1M52 -25L76 -1M40 -15H76" stroke="#87cbd0" /><path d="M11 48V14H29V48" fill="#176064" /><rect x="36" y="10" width="14" height="17" fill="#ffbb51" className="lit" style={{
            animationDelay: i + 's'
          }} /></g>)}
    <path d="M0 125Q141 104 249 126T450 111V145H0" fill="#103f44" />
    <g stroke="#143a40" strokeWidth="5" strokeLinecap="round" fill="none"><path d="M179 99L173 121M179 99L187 120M174 83L161 97M181 83L196 93L208 88M207 104L202 122M207 104L215 122" /></g>
    <path d="M168 100L171 76Q179 69 186 78L189 101" fill="#fcaf34" /><circle cx="178" cy="65" r="9" fill="#904629" /><path d="M169 65Q166 50 183 55L189 63L177 60Z" fill="#142f37" />
    <path d="M198 106L202 89H213L217 106" fill="#ffead3" /><circle cx="207" cy="82" r="7" fill="#75412d" />
    <path d="M190 27q7-4 12 3q3-8 11-8m7-11q6-3 10 2q3-6 10-6" fill="none" stroke="#204651" strokeWidth="2" />
    </svg></article>
    <div className={'atlas ' + (wide ? 'whole' : '')}><h2>Find your roof</h2>{map}</div>
    <article className="notes"><span className="stamp">03　/　PROJECT NOTES</span><h2 className="my-4">{site}</h2>
    {['Rooftop potential', 'Investment', 'Avoided emissions'].map((l, i) => <div key={l} className="flex flex-wrap justify-between border-b border-black/15 py-2 text-sm">{l}<b>{[max.toFixed(2) + ' kWp', money(investment), (gen * emission / 1000).toFixed(1) + ' tCO₂/year'][i]}</b></div>)}{energyFlow}</article>
  </div>;
  const [playing, play] = useState(false);
  React.useEffect(() => {
    if (!playing || (tab !== 'Overview' && tab !== 'Home')) return;
    const timer = setInterval(() => setHour(h => h >= 18 ? 6 : h + 1), 1350);
    return () => clearInterval(timer);
  }, [playing, tab]);
  const idx = nav.findIndex(([n]) => n === tab);
  const [years, setYears] = useState<number>(plan.data.years ?? 10);
  const [home, setHome] = useState<number>(plan.data.home ?? 0);
  const [year, setYear] = useState<number>(plan.data.year ?? 7);
  const go = (n: string) => {
    window.history.pushState(null,'','#'+n.toLowerCase().replace(/[^a-z]+/g,'-'))
    T(n);
    play(false);
    MM(false);
    window.scrollTo(0, 0);
  };
  React.useEffect(()=>{
    const sync=()=>{const current=nav.find(([name])=>name.toLowerCase().replace(/[^a-z]+/g,'-')===location.hash.slice(1));T(current?.[0]||'Home');MM(false);play(false)}
    sync(); window.addEventListener('popstate',sync);return ()=>window.removeEventListener('popstate',sync)
  },[])
  const headings = ['', 'Choose a rooftop', 'Follow the light', 'Share the sunshine', 'When does it pay off?', 'Compare your options', 'See the carbon savings'];
  const Icon = nav[Math.max(0, idx)][1];
  const chapter = <div className={'chapter ch' + idx}>
    <div><span className="stamp">{'0' + idx} / 06　 ·　 {tab.toUpperCase()}</span><h1>{headings[idx]}</h1><p>{site}　·　{cap.toFixed(2)} kWp　·　{fmt(gen)} kWh/year</p></div>
    <svg viewBox="0 0 330 180" aria-hidden="true">{Array.from({
        length: 12
      }, (_, i) => <path key={i} d={'M0 ' + (110 + i * 9) + ' Q90 ' + (-80 + i * 13) + ' 165 90 T350 ' + (30 + i * 12)} stroke="currentColor" opacity=".35" fill="none" />)}
    <circle cx="170" cy="90" r="68" fill="#fff7d9" /><circle cx="170" cy="90" r="80" stroke="currentColor" strokeDasharray="2 8" fill="none" className="orbit" />
    <Icon x="134" y="54" size={72} strokeWidth={1.2} color="#143e42" /></svg>
  </div>;
  const slider = (label: string, v: number, set: (n: number) => void, min: number, high: number, unit: string) => <label className="adjust">{label}<b>{v}{unit}</b><input type="range" min={min} max={high} value={v} onChange={e => set(+e.target.value)} /></label>;
  const band = (percent: number) => <div className="band"><i style={{
      width: Math.min(100, Math.max(0, percent)) + '%'
    }} /></div>;
  const ratio = strategy === 'Equal' ? 0 : strategy === 'Proportional' ? 1 : alpha;
  const portions = demand.map(d => gen * ((1 - ratio) / demand.length + ratio * d * 12 / total));
  const houseView = <div className="homes">
    <article className="ink"><span className="stamp">ALLOCATION PREVIEW　 /　{strategy}</span><h2>Household {home + 1}</h2><strong>{fmt(portions[home])} kWh</strong><p>Annual share · {fmt(demand[home] * 12)} kWh demand</p>{band(100 * portions[home] / (12 * demand[home]))}
    <p>{(100 * portions[home] / (12 * demand[home])).toFixed(1)}% of demand before credit limits</p>
    <div className="houseEdit">{field('Monthly usage (kWh)',demand[home],n=>setDemand(d=>d.map((x,i)=>i===home?Math.max(1,n):x)))}</div><p className="mt-5">Smart blends equal and demand-based shares. Alpha sets the demand weight. This preview leaves surplus with each home.</p></article>
    {panel('Select a household', <div className="houses">{demand.map((d, i) => <button key={i} aria-pressed={home === i} onClick={() => setHome(i)} aria-label={'House ' + (i + 1) + ', ' + d + ' kWh per month'}><svg viewBox="0 0 54 42" aria-hidden="true"><path d="M7 40V19L27 3L47 19V40Z" fill="currentColor" opacity=".17" /><path d="M1 22L27 2L53 22M7 18V40H47V18" fill="none" stroke="currentColor" strokeWidth="2" /><path d={'M10 38h34v-' + d / 32 + 'h-34Z'} fill="#ef9853" /></svg>H{i + 1}</button>)}<p>Window height shows monthly demand.</p></div>)}</div>;
  const cash = (n: number) => saving * n - investment;
  const ledger = <article className="ink ledger"><span className="stamp">CUMULATIVE NET SAVINGS</span><h2>{money(cash(year))}</h2><p>After {year} years, including the upfront investment</p>
    <svg viewBox="0 0 400 155" role="img" aria-label="Twenty years of constant annual savings less investment">{Array.from({
        length: 21
      }, (_, i) => {
        const h = 67 * Math.abs(cash(i)) / Math.max(1, investment, Math.abs(cash(20)));
        return <rect key={i} x={i * 19 + 3} y={cash(i) < 0 ? 77 : 77 - h} width="13" height={Math.max(1, h)} rx="3" fill={cash(i) < 0 ? '#ffae78' : '#76e1c8'} opacity={i === year ? 1 : .46} />;
      })}<path d="M0 77H400" stroke="white" /></svg>
    {slider('Projection year', year, setYear, 0, 20, '')}<p>Constant tariff and output. Excludes financing, inflation and degradation.</p></article>;
  const options = ['Budget first', 'Savings first', 'Climate first'];
  const scenarios = <div className="plans">{options.map((n, i) => {
      const size = cap * [.6, .8, 1][i],
        output = size * yieldK,
        spend = size * cost,
        net = (Math.min(output, total) * tariff * credit - spend * maintenance) * horizon - Math.max(0, spend - sub);
      return <button key={n} aria-pressed={priority === n} onClick={() => OP(n)}><span className="stamp">{[60, 80, 100][i]}% OF CAPACITY</span><h2>{n}</h2><strong>{size.toFixed(2)} kWp</strong>{band([60, 80, 100][i])}<p>{money(spend)} before subsidy</p><p>{fmt(output)} kWh / year</p><p>{money(net)} net over {horizon} years</p><p>{(output * emission / 1000).toFixed(2)} tCO₂ avoided / year</p><b>{target ? output >= target ? 'Meets target' : fmt(target - output) + ' kWh short' : 'No target set'}</b></button>;
    })}</div>;
  const forest = <article className="forest"><span className="stamp">AVOIDED EMISSIONS　 /　{years} YEARS</span><h2>{(years * gen * emission / 1000).toFixed(1)} tCO₂</h2>
    <svg viewBox="0 0 600 180" role="img" aria-label="Illustrative forest growing with the selected time horizon"><circle cx="455" cy="80" r="64" fill="#ffdf8c" /><path d="M0 124Q122 20 320 114T600 70V180H0" fill="#6eada0" />{Array.from({
        length: 25
      }, (_, i) => <g key={i} transform={'translate(' + (12 + i * 24) + ' 165)'}><g style={{
          transform: 'scaleY(' + (i < years ? 1 : .24) + ')',
          transition: 'transform .5s ' + i * .018 + 's'
        }}><path d="M0 0V-60" stroke="#21494a" strokeWidth="5" /><ellipse cy={-49 - i % 4 * 12} rx={16 + i % 3 * 3} ry={34 + i % 4 * 8} fill={['#195558', '#308276', '#649e6c'][i % 3]} /><path d="M0 -5V-85M0 -40L-10 -56M0 -60L9 -72" stroke="#dbeab2" fill="none" /></g></g>)}<path d="M0 164Q180 140 350 158T600 150V180H0" fill="#163d43" /></svg>
    {slider('Time horizon', years, setYears, 1, 25, ' years')}<p>Assumes steady generation and grid emissions. The trees illustrate time, not a tree equivalence.</p></article>;
  const t = (hour - 6) / 12,
    daylight = Math.sin(t * Math.PI);
  const snapshot={site,area,usable,density,budget,cost,tariff,pr,strategy,alpha,credit,sub,individual,isub,maintenance,target,horizon,emission,shade,height,neighbor,loss,self,exportRate,exportFraction,vnm,radius,direct,monthly,priority,years,home,year,demand}
  React.useEffect(()=>change({data:snapshot}),[site,area,usable,density,budget,cost,tariff,pr,strategy,alpha,credit,sub,individual,isub,maintenance,target,horizon,emission,shade,height,neighbor,loss,self,exportRate,exportFraction,vnm,radius,direct,monthly,priority,years,home,year,demand])
  const [sheet,display]=useState('Plans')
  const modal=React.useRef<HTMLDialogElement>(null)
  const [draft,edit]=useState(plan.name)
  function show(name:string){play(false);MM(false);edit(plan.name);display(name);modal.current?.showModal()}
  const reportRows=[
    ['Site',site],['Roof area',fmt(footprint)+' m²'],['Usable area',fmt(usable*footprint)+' m²'],['Budget',money(budget)],['System capacity',cap.toFixed(2)+' kWp'],['Annual generation',fmt(gen)+' kWh'],['Annual demand',fmt(total)+' kWh'],['Demand covered',share.toFixed(1)+'%'],['Net investment',money(investment)],['Annual net savings',money(saving)],['Simple payback',saving>0?(investment/saving).toFixed(1)+' years':'No payback'],['Avoided emissions',(gen*emission/1000).toFixed(2)+' tCO₂/year'],['Allocation',strategy],['Tariff',"₹"+tariff.toFixed(2)+' / kWh'],['Performance ratio',Math.round(pr*100)+'%'],['Shading',shade]]
  const note='Planning estimates based on a sample Bengaluru neighbourhood and editable assumptions. No measured roof survey or live weather data. Verify the site and tariff before investing.'
  const report=<div className="paper"><small>SOLARPACT　 /　 COMMUNITY SOLAR</small><h2>{plan.name}</h2><p>{new Date().toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'})} · {demand.length} households</p>
  {reportRows.map(([l,v])=><div key={l}><span>{l}</span><b>{v}</b></div>)}<p>{note}</p></div>
  const paper=React.useRef<HTMLDivElement>(null)
  function download(csv:boolean){
    const body=csv?'\uFEFFMonth,Estimated generation (kWh)\r\n'+months.map((m,i)=>m+','+values[i].toFixed(2)).join('\r\n'):'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SolarPact plan</title><style>body{font:16px system-ui;color:#113d40;margin:5% auto;padding:0 5%;max-width:670px}small{color:#a34b15}h2{font:36px Georgia;margin:14px 0;overflow-wrap:anywhere}.paper div{display:flex;gap:10px;justify-content:space-between;padding:9px 0;border-bottom:1px solid #ccd8cd}p{font-size:14px;line-height:1.5}@media print{body{margin:0;font-size:12pt}.paper div{padding:6px}}</style><body>'+paper.current?.innerHTML+'</body></html>'
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([body],{type:csv?'text/csv;charset=utf-8':'text/html;charset=utf-8'}))
    a.download=csv?'SolarPact-monthly.csv':'SolarPact-report.html'
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  }
  const desk=<><div className="desk">
    <button className="planName" onClick={()=>show('Plans')}><span>{plan.name}</span><ChevronDown size={15}/></button>
    <span className="status">{saved?'Saved in this browser':'Session only'}</span>
    <button className="help" onClick={()=>show('How estimates work')}>How it works</button>
    <button className="review" onClick={()=>show('Plan summary')}>Review plan <ArrowUpRight size={15}/></button>
  </div>
  <dialog ref={modal} aria-label={sheet} className="drawer" onClick={e=>{if(e.target===e.currentTarget)modal.current?.close()}}>
  <div className="inside"><div className="drawerTop"><b>{sheet}</b><button aria-label="Close" onClick={()=>modal.current?.close()}>×</button></div>
  {sheet==='Plans'?<>
    <h2>Your solar plans</h2><p>{saved?'Plans are stored on this browser only. Clearing site data removes them.':'Browser storage is unavailable. Download your summary before leaving.'}</p>
    <form onSubmit={e=>{e.preventDefault();if(draft.trim()){change({name:draft.trim()});modal.current?.close()}}}><label>Current plan name<input maxLength={48} value={draft} onChange={e=>edit(e.target.value)}/></label><button className="review" disabled={!draft.trim()}>Rename</button></form>
    <div className="choices"><button onClick={()=>create('New community '+(plans.length+1),{})}>+ New plan</button><button onClick={()=>create(plan.name.slice(0,39)+' (copy)',snapshot)}>Duplicate current</button></div>
    {plans.map(p=><button className="savedRow" key={p.id} onClick={()=>{modal.current?.close();openPlan(p.id)}}>{p.name}{p.id===plan.id?<Check size={18}/>:<ArrowUpRight size={18}/>}</button>)}
  </>:sheet==='Plan summary'?<>
    <div ref={paper}>{report}</div>
    <div className="choices"><button onClick={()=>download(false)}><Download size={15}/> Report</button><button onClick={()=>download(true)}>Monthly CSV</button></div>
    <p>Open the downloaded HTML report in a browser to print or save as PDF.</p></>:<>
    <h2>From roof to estimate</h2>
    <p>{note}</p>
    {['Choose a sample roof or enter a measured area. Capacity is limited by both usable space and budget.','Adjust performance and shading. The baseline is 1,460 kWh per kWp per year at a 75% performance ratio.','Choose a sharing rule and edit each household’s monthly consumption.','Review your budget and tariff. Annual savings deduct maintenance from credited energy value.','Compare fixed installation sizes without altering the base plan.','See how generation and the grid emission factor affect estimated CO₂ savings.'].map((v,i)=><button key={v} className="guide" onClick={()=>{modal.current?.close();go(nav[i+1][0])}}><b>{nav[i+1][0]} ↗</b>{v}</button>)}
    </>}</div></dialog></>
  const logo=<button className="wordmark" onClick={()=>go('Home')} aria-label="SolarPact home"><i aria-hidden="true"><u/><u/><u/><u/></i>solarpact<span>.</span></button>
  if(tab==='Home')return <div className="landing">
    <header>{logo}<nav><button onClick={()=>go('Home')}>Home</button><button onClick={()=>go('Overview')}>Solar planner</button><button onClick={()=>go('FairShare')}>FairShare</button><button onClick={()=>go('Impact')}>Impact & savings</button></nav><button className="launch" onClick={()=>go('Overview')}>Open planner <ArrowUpRight size={18}/></button></header>
    <main>
    <section className="intro">
      <div><small>Community solar, reimagined</small>
      <h1>Power<br/>belongs<br/>to <em>everyone.</em></h1>
      <p>One rooftop. Many households. A smarter way to plan, share and benefit from solar energy.</p>
      <div className="actions"><button className="launch" onClick={()=>go('Site assessment')}>Explore solar potential <ArrowUpRight size={18}/></button><a href="#steps">How it works ↓</a></div>
      <aside>✳　Built by <b>Team HELIO X</b><br/>CODE4CLIMATE · CHRIST University</aside></div>
      <div className="photo">
      <img src={rooftop} alt="Illustrative Bengaluru apartment rooftops with solar panels" style={{filter:'brightness('+(.53+.47*daylight)+') saturate('+(.8+daylight*.2)+')'}} onError={e=>e.currentTarget.hidden=true}/>
      <div className="light" style={{left:(10+80*t)+'%',top:(43-24*daylight)+'%'}}/>
      <small>Shared solar</small><b>Bengaluru, India</b>
      <button className="tile" onClick={()=>go('Overview')}>Community scenario <ArrowUpRight size={20}/><strong>{cap.toFixed(2)} kWp</strong>Planned capacity</button>
      <div className="timebar"><button aria-label={playing?'Pause sun study':'Play sun study'} onClick={()=>play(!playing)}>{playing?'Ⅱ':'▶'}</button>Sun study<input aria-label="Illustrative time of day" type="range" min={6} max={18} value={hour} onChange={e=>{play(false);setHour(+e.target.value)}}/>{hour}:00</div>
      </div>
    </section>
    <section className="outputs"><div><small>Current scenario</small><h2>See what shared solar can do.</h2><button onClick={()=>go('Financials')}>Adjust the assumptions ↗</button></div>
    {[[fmt(gen),'kWh / year','Estimated generation'],[demand.length,'households','Community size'],[(gen*emission/1000).toFixed(1),'tonnes CO₂ / year','Estimated avoided emissions']].map(([n,u,l])=><div key={l}><strong>{n}</strong>{u}<p>{l}</p></div>)}</section>
    <section id="steps"><small>From rooftop to household</small><h2>Better decisions. <em>Shared opportunity.</em></h2><div>{[1,2,3,4].map((i)=>{const [name,Mark]=nav[i];return <button key={name} onClick={()=>go(name)}><Mark/><b>{['','Assess the roof','Forecast generation','Share the benefits','Understand the impact'][i]} ↗</b>{['','Estimate usable space and solar capacity.','Explore seasonal output and shading.','Compare household allocations.','Review project costs and savings.'][i]}</button>})}</div></section>
    <section className="start"><h2>Make your roof work for the community.</h2><button className="launch" onClick={()=>go('Overview')}>Start a scenario ↗</button></section>
    </main><footer>Team HELIO X · CODE4CLIMATE 2026 · CHRIST University, Bengaluru<br/>Illustrative estimates for preliminary planning.</footer></div>
  return <div className="pact min-h-screen" data-still={still}>
  <header className="flex items-center justify-between py-4 gap-4 flex-wrap">
  {logo}
  <button className="md:hidden" aria-label="Sections" aria-expanded={menu} onClick={() => MM(!menu)}><Menu /></button>
  <nav className={(menu ? 'flex' : 'hidden') + ' md:flex flex-wrap gap-1'}>{nav.map(([n, Icon]) => <button key={n} aria-pressed={tab === n} onClick={() => {
          go(n);
          MM(false);
          play(false);
        }}>{n}</button>)}</nav>
  <button className="motionSwitch" aria-pressed={still} onClick={() => {
        stopMotion(!still);
        play(false);
      }}>{still ? 'Motion off' : 'Motion on'}</button></header>
  <main>{desk}
  {tab === 'Overview' ? <div className="scene">
  <svg role="img" className="vista" viewBox="0 0 900 400" preserveAspectRatio="xMidYMid slice" aria-label="Illustrative rooftop solar array in Bengaluru">
  <defs>
  <linearGradient id="sky" x2="0" y2="1"><stop stopColor="#459dba" /><stop offset=".5" stopColor="#ffdf99" /><stop offset="1" stopColor="#ff7852" /></linearGradient>
  <linearGradient id="pv" x2="1" y2="1"><stop stopColor="#56acc0" /><stop offset=".45" stopColor="#23547b" /><stop offset="1" stopColor="#102840" /></linearGradient>
  <pattern id="cells" width="55" height="40" patternUnits="userSpaceOnUse"><path d="M0 0H55V40H0Z" fill="none" stroke="#e2faff" strokeWidth="2" /><path d="M11 0V40M22 0V40M33 0V40M44 0V40M0 20H55" stroke="#b7edff" opacity=".55" strokeWidth=".65" /></pattern>
  </defs>
  <path fill="url(#sky)" d="M0 0H900V400H0Z" />
  <rect width="900" height="400" fill="#bd3942" opacity={.74 * (1 - daylight)} style={{
            transition: 'opacity 1s'
          }} />
  <path d="M300 208Q560 -54 820 208" fill="none" stroke="white" strokeDasharray="3 6" />
  <g style={{
            transform: 'translate(' + (300 + 520 * t) + 'px,' + (208 - 524 * t * (1 - t)) + 'px)',
            transition: 'transform 1.2s linear'
          }}>
  {[122, 86, 60, 41].map(r => <circle key={r} r={r} fill="#fff6b0" opacity={r === 41 ? 1 : .19} stroke="#fffad4" />)}</g>
  <g className="drift" fill="#fff4da" opacity=".65"><path d="M600 125q15-9 37-8q22-30 58-6q35-4 65 14Z M205 74q24-8 45-7q32-28 62 1l46 6Z" /></g>
  <path fill="#ce886f" d="M0 240L350 190L450 212L560 184L613 193L750 151L900 175V400H0" />
  <path fill="#786677" d="M0 260L365 178L506 229L670 190L747 199L900 155V400H0" />
  {Array.from({
            length: 40
          }, (_, i) => <g key={i} transform={'translate(' + i * 24 + ' ' + (208 + 22 * Math.sin(i * 7) + 13 * Math.cos(i * 3)) + ')'}><rect width="30" height="100" fill="#426272" /><rect width="6" height="85" fill="#ebad7b" /><path d="M12 7h13M12 14h13M12 21h13" stroke="#ffdc99" strokeDasharray="3 2" /></g>)}
  <path fill="#163f47" d="M0 260Q450 180 620 282L900 210V400H0" />
  {[350, 646].map((x, i) => <g key={x} transform={'translate(' + x + ' ' + (i ? 277 : 311) + ')'}>
  <path d="M-48 0H252V150H-48" fill="#f6b67f" /><path d="M137 0H252V150H137" fill="#a45144" />
  {[0, 1, 2, 3].map(j => <rect key={j} x={j * 42 - 26} y="25" width="24" height="50" fill="#224754" stroke="#fff1ba" strokeWidth="4" />)}
  <g transform="skewX(-31) translate(-40 -80)"><rect width="275" height="80" fill="url(#pv)" stroke="#132e43" strokeWidth="7" /><rect width="275" height="80" fill="url(#cells)" /></g></g>)}
  <g transform="translate(399 259) skewX(-36)"><rect width="495" height="160" fill="url(#pv)" stroke="#f9d5ad" strokeWidth="5" /><rect width="495" height="160" fill="url(#cells)" /><path d="M0 1H495" stroke="#fffbc8" strokeWidth="4" strokeDasharray="46 449" className="shine" /></g>
  </svg>
  <div className="copy"><small>BENGALURU　 /　 {demand.length} HOMES</small>
  <h1>Shared solar,<br /><i>one rooftop.</i></h1>
  <p>{site} · {fmt(footprint)} m² · {cap.toFixed(2)} kWp planned</p>
  <button onClick={() => go('Site assessment')}>Configure site <ArrowUpRight size={17} /></button></div>
  <div className="study"><button disabled={still} onClick={() => play(!playing)}>{still ? "Manual" : playing ? "Ⅱ Pause" : "▶ Play"}</button> Sun study <input aria-label="Hour of day" type="range" min="6" max="18" value={hour} onChange={e => {
            play(false);
            setHour(+e.target.value);
          }} />{String(hour).padStart(2, '0')}:00</div>
  </div> : chapter}
{tab === 'Overview' && <><div className="stats grid grid-cols-2 lg:grid-cols-4">{metric('Planned capacity', cap.toFixed(2), 'kWp')}{metric('Annual generation', fmt(gen), 'kWh / year')}{metric('Annual net savings', money(saving), 'INR / year')}{metric('Simple payback', saving > 0 ? (investment / saving).toFixed(1) : 'N/A', 'years')}</div>{garden}</>}
{idx > 0 && <div className="work" key={idx}>
{tab === 'Site assessment' && <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">{panel('Building selection', <>{map}{select('Rooftop source', site, S, ['Manual area', ...buildings.map(b => b.id)])}</>)}{panel('Roof parameters', <div className="grid gap-4"><div className="roofGrid">{Array.from({
                length: 40
              }, (_, i) => <i key={i} style={{
                opacity: i < Math.round(40 * usable) ? 1 : .15
              }} />)}</div>{slider('Usable surface', Math.round(usable * 100), v => U(v / 100), 0, 100, '%')}<p>{fmt(usable * footprint)} m² available for panels</p>{field('Manual area (m²)', area, A)}{field('Usable fraction (0–1)', usable, v => U(Math.min(1, v)), .05)}{field('Area per kWp (m²)', density, D, .5)}{metric('Selected footprint', fmt(footprint), 'm²')}{metric('Maximum capacity', max.toFixed(2), 'kWp')}</div>)}</div>}
{tab === 'Solar & shading' && <div className="grid gap-4 xl:grid-cols-2">{panel('Solar assumptions', <div className="grid gap-4">{field('Performance ratio', pr, v => P(Math.min(1, v)), .05)}{select('Shading model', shade, SH, ['Off', 'Monthly losses', 'Structural geometry'])}{shade === 'Monthly losses' && <div className="grid grid-cols-3 gap-2">{monthly.map((v, i) => <div key={i}>{field('Month ' + (i + 1), v, n => ML(old => old.map((x, j) => i === j ? Math.min(1, n) : x)), .01)}</div>)}</div>}{shade === 'Structural geometry' && <>{field('Target height (m)', height, HT)}{field('Neighbour height (m)', neighbor, N)}{field('Neighbour radius (m)', radius, R)}{field('Direct fraction', direct, v => DF(Math.min(1, v)), .05)}{field('Illustrative loss fraction', loss, v => L(Math.min(1, v)), .01)}<p className="text-xs">Height and distance are site notes. Only the loss fraction affects this estimate.</p></>}</div>)}<article className="ink"><span className="stamp">ESTIMATED ANNUAL YIELD</span><h2>{fmt(gen)} kWh</h2>{slider('Performance ratio', Math.round(pr * 100), n => P(n / 100), 0, 100, '%')}<div className="sunbars">{values.map((v, i) => <button key={i} aria-label={months[i] + ' ' + fmt(v) + ' kWh'} aria-pressed={month === i} onClick={() => pick(i)}><i style={{
                  height: 140 * v / Math.max(1, ...values)
                }} />{months[i][0]}</button>)}</div><p>{months[month]} · {fmt(values[month])} kWh</p><p>Illustrative seasonal profile. Monthly losses are averaged over the year.</p></article></div>}
{tab === 'FairShare' && <>{panel('Allocation preferences', <div className="grid gap-4 md:grid-cols-3">{select('Strategy', strategy, Q, ['Smart', 'Equal', 'Proportional'])}{field('Alpha', alpha, v => H(Math.min(1, v)), .1)}{field('Credit utilisation', credit, v => J(Math.min(1, v)), .1)}</div>)}{houseView}</>}
{tab === 'Financials' && <div className="grid gap-4 xl:grid-cols-2">{panel('Investment and tariff', <div className="grid grid-cols-2 gap-3">{field('Budget (INR)', budget, B)}{field('Cost per kWp', cost, n=>C(Math.max(1,n)))}{field('Tariff (INR/kWh)', tariff, F, .5)}{field('Community subsidy', sub, K)}{field('Individual subsidy', isub, IS)}{field('Individual capacity', individual, I, .5)}{field('Maintenance rate', maintenance, M, .01)}{field('Self-consumption fraction', self, v => SC(Math.min(1, v)), .05)}{field('Export tariff', exportRate, ER, .5)}{field('Export fraction', exportFraction, v => EF(Math.min(1, v)), .05)}{field('VNM credit utilisation', vnm, v => V(Math.min(1, v)), .05)}</div>)}<div>{ledger}{panel('Financial overview', <div className="grid gap-3">{metric('Net investment', money(investment), 'INR')}{metric('Net annual savings', money(saving), 'INR/year')}{metric('Simple payback', saving > 0 ? (investment / saving).toFixed(1) : 'N/A', 'years')}<p className="text-xs">The main estimate uses community credits. Alternative billing estimates below are separate and exclude maintenance.</p><div className="altRates"><b>Alternative billing estimates</b><p>Individual installation · {money(Math.max(0,individual*cost-isub))} upfront</p><p>Self-use and export · {money(Math.min(total,gen*self)*tariff+gen*Math.min(exportFraction,1-self)*exportRate)}/year</p><p>Virtual net metering · {money(Math.min(total,gen)*tariff*vnm)}/year</p><small>Export is limited to the energy left after self-use.</small></div></div>)}</div></div>}
{tab === 'Optimisation' && <>{panel('Planning constraints', <div className="grid gap-3 md:grid-cols-3">{field('Budget', budget, B)}{field('Target annual generation (0 = none)', target, G)}{field('Horizon (years)', horizon, Y)}{select('Installation priority', priority, OP, ['Budget first', 'Savings first', 'Climate first'])}</div>)}<p className="my-5">Compare three illustrative sizes. Selecting a card highlights it without changing your base plan. These are fixed scenarios, not optimiser results.</p>{scenarios}</>}
{tab === 'Impact' && <div className="impactLayout">{forest}<div>{panel('Environmental assumptions', field('Grid emission factor (kg CO₂/kWh)', emission, E, .001))}<div className="mt-4 grid gap-3 md:grid-cols-2">{metric('Estimated avoided emissions', (gen * emission / 1000).toFixed(2), 'tCO₂ / year')}{metric('Renewable generation', fmt(gen), 'kWh / year')}</div></div></div>}
<div className="turn"><button onClick={() => go(nav[idx - 1][0])}>← {nav[idx - 1][0]}</button><button onClick={() => go(nav[(idx + 1) % 7][0])}>{idx === 6 ? 'Back to overview' : nav[idx + 1][0]} →</button></div></div>}
<footer className="productFoot"><b>SolarPact</b><span>Illustrative estimates · Bengaluru sample map</span><button onClick={()=>show('Plans')}>My plans</button><button onClick={()=>show('How estimates work')}>Methodology</button><button onClick={()=>show('Plan summary')}>Export report ↗</button></footer></main></div>;
}