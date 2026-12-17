import React, { useEffect, useState } from 'react';
import './style.css';
import { Science } from './Science';
import { BillScan } from './BillScan';
import { SolarGuide } from './SolarGuide';
import { RoofExplanation, PlanTools } from './PlanTools';
import RoofMap from './RoofMap.jsx';
const solarHero = '/assets/solar-hero.webp';
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
type Section = 'overview' | 'rooftop' | 'optimizer' | 'fairshare' | 'economics' | 'science' | 'risk' | 'seasonal' | 'guide';
type Priority = 'Budget First' | 'Savings First' | 'Climate First';
const PRIORITIES: {id:Priority,key:string,description:string}[] = [
 {id:'Budget First',key:'budget_first',description:'Lowest investment meeting your target'},
 {id:'Savings First',key:'savings_first',description:'Best projected net benefit over the planning horizon'},
 {id:'Climate First',key:'climate_first',description:'Maximum feasible solar generation'}];
const fmt = (n: number | null | undefined, decimals = 0) => n == null || !Number.isFinite(n) ? '—' : n.toLocaleString('en-IN', {
  minimumFractionDigits: decimals,
  maximumFractionDigits: decimals
});
const money = (n: number | null | undefined) => n == null ? '—' : '₹' + fmt(n);
const compactMoney = (n: number | null | undefined) => n == null ? '—' : Math.abs(n) >= 100000 ? '₹' + fmt(n / 100000, 2) + 'L' : money(n);
type Strategy = 'equal' | 'smart' | 'demand';
const STRATEGIES: {
  id: Strategy;
  label: string;
}[] = [{
  id: 'equal',
  label: 'Equal split'
}, {
  id: 'smart',
  label: 'Smart allocation'
}, {
  id: 'demand',
  label: 'By demand'
}];
function Mark({
  light = false
}: {
  light?: boolean;
}) {
  return <span className={'sp-wordmark ' + (light ? 'sp-wordmark-light' : '')}><span className="sp-logo"><i /><i /><i /><i /></span>solarpact<span className="sp-logo-dot">.</span></span>;
}
function Arrow({
  className = ''
}: {
  className?: string;
}) {
  return <span className={'sp-arrow ' + className} aria-hidden="true">↗</span>;
}
function SectionLabel({
  children
}: {
  children: React.ReactNode;
}) {
  return <span className="sp-section-label"><span className="sp-section-dot" />{children}</span>;
}
function Metric({
  label,
  value,
  unit,
  note
}: {
  label: string;
  value: string;
  unit?: string;
  note: string;
}) {
  return <div className="sp-metric"><span className="sp-metric-label">{label}</span><strong>{value}{unit && <small> {unit}</small>}</strong><span className="sp-metric-note">{note}</span></div>;
}
function Range({
  label,
  value,
  min,
  max,
  step = 1,
  onChange,
  display
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (v: number) => void;
  display: string;
}) {
  return <label className="sp-range"><span><b>{label}</b><em>{display}</em></span><input aria-label={label} type="range" min={min} max={max} step={step} value={value} onChange={e => onChange(+e.target.value)} style={{
      '--range-pct': (value - min) / (max - min) * 100 + '%'
    } as React.CSSProperties} /></label>;
}
function NumberInput({
  label,
  value,
  onChange,
  prefix,
  suffix,
  min = 0,
  max = 100000000,
  step = 1, disabled = false
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  prefix?: string;
  suffix?: string;
  min?: number;
  max?: number;
  step?: number;
  disabled?: boolean;
}) {
  return <label className="sp-number"><span>{label}</span><div>{prefix && <span>{prefix}</span>}<input aria-label={label} type="number" disabled={disabled} value={value} min={min} max={max} step={step} onChange={e => onChange(Math.max(min, Math.min(max, Number(e.target.value) || min)))} />{suffix && <span>{suffix}</span>}</div></label>;
}
export const Solarpact = () => {
  const [page, setPage] = useState<'home' | 'planner'>('home');
  const [navOpen, setNavOpen] = useState(false);
  const [area, setArea] = useState(1000),
    [usable, setUsable] = useState(65),
    [budget, setBudget] = useState(1650000);
  const [cost, setCost] = useState(55000),
    [tariff, setTariff] = useState(8),
    [shading, setShading] = useState(false),
    [factor, setFactor] = useState(.727);
  const [strategy, setStrategy] = useState<Strategy>('smart'),
    [mix, setMix] = useState(50);
  const [exportRate, setExportRate] = useState(3);
  const [advanced, setAdvanced] = useState(false),
    [activeMonth, setActiveMonth] = useState<number | null>(null);
  const [section, setSection] = useState<Section>('overview');
  const [showAll, setShowAll] = useState(false);
  const [tour, setTour] = useState(false);
  const [buildingId,setBuildingId] = useState<string|null>(null);
  const [priority,setPriority] = useState<Priority>('Savings First');
  const [generationTarget,setGenerationTarget] = useState(8000);
  const [horizon,setHorizon] = useState(10);
  const [result,setResult] = useState<any>(null);
  const [busy,setBusy] = useState(true);
  const [error,setError] = useState('');
  const [retry,setRetry] = useState(0);
  const [demands,setDemands] = useState<number[]|null>(null);
  useEffect(()=>{
    const controller = new AbortController();
    setBusy(true);setError('');
    const timer=window.setTimeout(async()=>{
     try {
      const response=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},signal:controller.signal,body:JSON.stringify({
       household_demands:demands,total_area_m2:area,usable_fraction:usable/100,budget_inr:budget,cost_per_kw:cost,tariff,alpha:mix/100,strategy,priority,
       building_id:buildingId,shading:!!buildingId&&shading,emission_factor:factor,export_tariff:exportRate,target_annual_generation_kwh:generationTarget,horizon_years:horizon
      })});
      const data=await response.json();
      if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Invalid scenario inputs');
      if(!data.solar || !data.roof || !data.finance || !Array.isArray(data.fairshare))throw new Error('Incomplete engine response');
      if(!controller.signal.aborted)setResult(data);
     }catch(e){if(!controller.signal.aborted)setError(e instanceof Error?e.message:'Could not connect to the SOLARPACT API.')}
     finally {if(!controller.signal.aborted)setBusy(false)}
    },200);
    return ()=>{window.clearTimeout(timer);controller.abort()};
  },[area,usable,budget,cost,tariff,strategy,mix,priority,buildingId,shading,factor,exportRate,generationTarget,horizon,retry,demands]);
  // Results displayed below are returned by the repository's real Python engines.
  const c = {
    capacity:result?.assumptions?.selected_capacity_kw ?? 0,
    maxCapacity:result?.roof?.max_capacity_kw ?? 0,
    totalArea:result?.roof?.total_area_m2 ?? 0,
    usableArea:result?.roof?.usable_area_m2 ?? 0,
    monthly:(result?.solar?.monthly_generation??[]).map((row:any)=>Number(row.generation_kwh)),
    annual:result?.solar?.annual_generation_kwh??0,
    avg:result?.solar?.average_monthly_generation_kwh??0,
    households:(result?.fairshare??[]).map((h:any)=>({id:String(h.household_id),demand:Number(h.monthly_consumption_kwh),allocation:Number(h.allocated_kwh),used:Number(h.utilized_kwh),saving:Number(h.monthly_savings_inr)})),
    count:result?.assumptions?.household_count??0,
    demand:result?.assumptions?.annual_demand_kwh??0,
    used:result?.finance?.annual_utilized_energy_kwh??0,
    gross:result?.finance?.annual_gross_savings_inr??0,
    investment:result?.finance?.net_cost_inr??0,
    maintenance:result?.finance?.annual_maintenance_inr??0,
    net:result?.finance?.annual_net_savings_inr??0,
    payback:result?.finance?.payback_years??null,
    carbon:result?.impact?.annual_co2_avoided_tonnes??0,
    utilization:result?.finance?.allocation_efficiency_pct??0,
    shadeLoss:result?.shading?.annual_shading_loss_pct??0,
    shadingModel:result?.shading?.model??'Not modelled',
    shadeEnabled:!!result?.shading?.enabled,
    unshaded:result?.shading?.annual_unshaded_generation_kwh??0,
    shadeKwh:result?.shading?.annual_shading_loss_kwh??0,
    shared:result?.community?.shared,
    individual:result?.community?.individual,
    scenarios:result?.financial_scenarios,
    optimizer:result?.optimization,
  };
  const fresh=!!result&&!busy&&!error;
  const selectBuilding=(id:string)=>{setBuildingId(id);setPriority('Savings First')};
  const manualMode=()=>{setBuildingId(null);setShading(false);setPriority('Savings First')};
  const openPlanner = (target: Section = 'overview') => {
    setPage('planner');
    setSection(target);
    setNavOpen(false);
    document.getElementById('solar-planner')?.scrollIntoView({ block: 'start', behavior: 'smooth' });
  };
  const goHome = () => {
    setPage('home');
    setNavOpen(false);
    document.getElementById('solar-home')?.scrollIntoView({ block: 'start', behavior: 'smooth' });
  };
  const reset = () => {
    setDemands(null);
    setArea(1000);
    setUsable(65);
    setBudget(1650000);
    setCost(55000);
    setTariff(8);
    setShading(false);setBuildingId(null);setPriority('Savings First');setGenerationTarget(8000);setHorizon(10);
    setFactor(.727);
    setExportRate(3);
    setStrategy('smart');
    setMix(50);
  };
  const download = () => {
    const rows = [['Household', 'Monthly demand (kWh)', 'Allocated (kWh)', 'Utilised (kWh)', 'Monthly gross savings (INR)'], ...c.households.map(h => [h.id, h.demand, h.allocation.toFixed(2), h.used.toFixed(2), h.saving.toFixed(2)])];
    const blob = new Blob([rows.map(r => r.join(',')).join('\n')], {
      type: 'text/csv'
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'SOLARPACT_FairShare_demo.csv';
    a.click();
    URL.revokeObjectURL(url);
  };
  const maxMonth = Math.max(...c.monthly, 1);
  const pageTitles:Record<Section,string> = {overview:'Solar assessment',rooftop:'Rooftop map',optimizer:'Budget optimiser',fairshare:'FairShare allocation',economics:'Economics & impact',science:'Science & calculators',risk:'Financial risk',seasonal:'Seasonal energy balance',guide:'Your solar journey'};
  const pageDescriptions:Record<Section,string> = {
   overview:'Estimate rooftop capacity, seasonal generation and budget feasibility.',
   rooftop:'Select a cached Bengaluru building footprint or enter a rooftop area manually.',
   optimizer:'Compare genuine Python engine installation scenarios under your constraints.',
   fairshare:'Distribute estimated solar generation across the community and compare allocation strategies.',
   economics:'Evaluate indicative cost, allocation-adjusted savings and environmental impact.',science:'Explore formulas and data.',risk:'Explore financial uncertainty.',seasonal:'Compare monthly supply and demand.',guide:'Explore access, participation and next steps.'};
  return <div className="sp-site" id="solar-home">
   <header className="sp-header">
    <a href="#solar-home" className="sp-brand-button" onClick={goHome} aria-label="Solarpact home"><Mark /></a>
    <nav className={'sp-nav ' + (navOpen ? 'sp-nav-open' : '')} aria-label="Main navigation">
     <a href="#solar-home" className={page === 'home' ? 'sp-nav-active' : ''} onClick={goHome}>Home</a>
     <a href="#solar-planner" className={page === 'planner' && ['overview','rooftop','optimizer'].includes(section) ? 'sp-nav-active' : ''} onClick={() => openPlanner('overview')}>Solar planner</a>
     <a href="#solar-planner" className={page === 'planner' && section === 'fairshare' ? 'sp-nav-active' : ''} onClick={() => openPlanner('fairshare')}>FairShare</a>
     <a href="#solar-planner" className={page === 'planner' && section === 'economics' ? 'sp-nav-active' : ''} onClick={() => openPlanner('economics')}>Impact & savings</a>
    </nav>
    <a href="#solar-planner" className="sp-header-cta" onClick={() => openPlanner()}>Open planner <Arrow /></a>
    <button className="sp-mobile-menu" onClick={() => setNavOpen(!navOpen)} aria-expanded={navOpen} aria-label="Toggle navigation">{navOpen ? '×' : '☰'}</button>
   </header>
   <>
    <main>
     <section className="sp-hero">
      <div className="sp-hero-copy">
       <SectionLabel>COMMUNITY SOLAR, REIMAGINED</SectionLabel>
       <h1>Power belongs<br />to <span>everyone.</span></h1>
       <p className="sp-hero-description">One rooftop. Many households. A smarter way to plan, share and benefit from solar energy.</p>
       <div className="sp-hero-actions"><a href="#solar-planner" className="sp-primary" onClick={() => openPlanner()}>Explore solar potential <Arrow /></a><button className="sp-text-btn" onClick={() => {
                setTour(true);
                document.getElementById('sp-how')?.scrollIntoView({
                  behavior: 'smooth'
                });
              }}>How it works <span>↓</span></button></div>
       <div className="sp-hero-credit"><span className="sp-helio-symbol">✳</span><span>Built by <b>Team HELIO X</b><br /><span>CODE4CLIMATE · CHRIST University</span></span></div>
      </div>
      <div className="sp-hero-image">
       <img src={solarHero} alt="Illustrative aerial view of apartment buildings fitted with solar panels" />
       <div className="sp-photo-overlay" />
       <div className="sp-image-top"><span><span className="sp-pulse" /> SHARED SOLAR</span><span>BENGALURU, INDIA</span></div>
       <div className="sp-photo-card">
        <div className="sp-sun-icon">☀</div><div><span>Example community scenario</span><strong>{result ? fmt(c.capacity,1) : '—'} <small>kWp</small></strong><span>Feasible installed capacity</span></div>
        <a href="#solar-planner" aria-label="Explore example community scenario" className="sp-photo-button" onClick={() => openPlanner()}><Arrow /></a>
       </div>
       <div className="sp-image-caption">ILLUSTRATIVE ROOFTOP VISUAL</div>
      </div>
     </section>
     <section className="sp-scenario-strip" aria-label="Illustrative solar scenario">
      <div className="sp-strip-intro"><span className="sp-section-label sp-light-label"><span className="sp-section-dot" />DEMO SCENARIO</span><h2>See what shared<br />solar can do.</h2><a href="#solar-planner" onClick={() => openPlanner()}>Adjust the assumptions <Arrow /></a></div>
      <div className="sp-strip-stat"><strong>{result?fmt(c.annual):'—'}</strong><span>kWh / year</span><p>Estimated generation</p></div>
      <div className="sp-strip-stat"><strong>{result?fmt(c.count):'—'}</strong><span>households</span><p>Synthetic community dataset</p></div>
      <div className="sp-strip-stat"><strong>{result?fmt(c.carbon,1):'—'}</strong><span>tonnes CO₂ / year</span><p>Potential avoided grid emissions</p></div>
     </section>
     <section id="sp-how" className={'sp-how ' + (tour ? 'sp-tour' : '')}>
      <div className="sp-how-heading"><SectionLabel>FROM ROOFTOP TO HOUSEHOLD</SectionLabel><h2>Better decisions.<br />Shared opportunity.</h2><p>Turn a community's available roof space, budget and energy demand into a transparent solar scenario.</p></div>
      <div className="sp-process">
       <button onClick={() => openPlanner('rooftop')}><span className="sp-process-icon">▦</span><span><b>Assess the roof</b><small>Estimate usable area and feasible solar capacity.</small></span><Arrow /></button>
       <button onClick={() => openPlanner('overview')}><span className="sp-process-icon">☀</span><span><b>Forecast generation</b><small>Compare seasonal solar yield and shading assumptions.</small></span><Arrow /></button>
       <button onClick={() => openPlanner('fairshare')}><span className="sp-process-icon">◎</span><span><b>Share the benefits</b><small>Test equal, demand-based or hybrid energy allocation.</small></span><Arrow /></button>
       <button onClick={() => openPlanner('economics')}><span className="sp-process-icon">₹</span><span><b>Understand the impact</b><small>Explore cost, estimated savings and climate benefits.</small></span><Arrow /></button>
      </div>
     </section>
     <section className="sp-callout"><div><SectionLabel>PLANNING IS THE FIRST STEP</SectionLabel><h2>Make your roof<br />work for the community.</h2></div><a href="#solar-planner" className="sp-primary" onClick={() => openPlanner()}>Start a scenario <Arrow /></a></section>
    </main>
   </>
   <section className="sp-app" id="solar-planner" aria-label="Interactive solar planner">
     <div className="sp-app-heading"><div><SectionLabel>SHARED SOLAR DECISION SUPPORT</SectionLabel><h1>{pageTitles[section]}<span>.</span></h1><p>{pageDescriptions[section]}</p></div><div className="sp-demo-label" role="status"><span className={fresh?"sp-pulse":"sp-status-pending"} /> {error?"API needs attention":busy?"Calculating scenario…":"Python engine connected"}<br /><small>Bengaluru · {demands?'custom':'example'} household demand</small></div></div>
     <div className="sp-planner">
      <aside className="sp-controls">
       <div className="sp-panel"><h3>What do you want to explore?</h3><p>Choose a goal, then enter your rooftop area and budget below.</p><div className="science-guide"><button className="sp-small-button" onClick={()=>{setPriority('Budget First');setSection('optimizer')}}>Affordability</button><button className="sp-small-button" onClick={()=>{setPriority('Savings First');setSection('economics')}}>Savings</button><button className="sp-small-button" onClick={()=>{setPriority('Climate First');setSection('overview')}}>Climate impact</button><button className="sp-small-button" onClick={()=>setSection('fairshare')}>Share credits</button><button className="sp-small-button" onClick={()=>setSection('risk')}>Financial risk</button><button className="sp-small-button" onClick={()=>setSection('guide')}>Help me plan</button><button className="sp-small-button" onClick={()=>setSection('science')}>Learn the formulas</button></div></div><div className="sp-control-heading"><h2>Scenario inputs</h2><button onClick={reset} className="sp-reset">Reset ↺</button></div>
       <div className="sp-subtitle">YOUR ELECTRICITY USE</div><p>{demands?'Your household inputs':'Example household data'}</p><button className="sp-small-button" onClick={()=>setDemands(demands?null:[280])}>{demands?'Use demo data':'Enter my consumption'}</button>{demands&&<><NumberInput label="Participating households" value={demands.length} min={1} max={100} onChange={v=>setDemands(old=>Array.from({length:Math.floor(v)},(_,i)=>old?.[i]??280))}/>{demands.map((d,i)=><NumberInput key={i} label={'Household '+(i+1)+' monthly units'} value={d} suffix="kWh" min={0} max={100000} onChange={v=>setDemands(old=>old!.map((x,j)=>j===i?v:x))}/>)}</>}<div className="sp-subtitle">ROOFTOP</div>
       <NumberInput label="Total rooftop area" value={buildingId&&result?c.totalArea:area} onChange={setArea} disabled={!!buildingId} suffix="m²" min={0} max={10000} step={50} />
       <div className="sp-map-actions"><button className="sp-small-button" onClick={()=>setSection('rooftop')}>Choose mapped rooftop</button>{buildingId&&<button className="sp-reset" onClick={manualMode}>Use manual area</button>}</div>
       {buildingId&&<p className="sp-note">Selected footprint: {buildingId}</p>}
       <Range label="Usable rooftop" value={usable} min={0} max={100} onChange={setUsable} display={usable + '%'} />
       <div className="sp-capacity-readout"><span>Maximum rooftop capacity</span><strong>{result?fmt(c.maxCapacity,1):'—'} kWp</strong></div>
       <div className="sp-subtitle">PROJECT BUDGET</div>
       <NumberInput label="Available budget" value={budget} onChange={setBudget} prefix="₹" min={0} max={10000000} step={10000} />
       <label className="sp-check"><input type="checkbox" checked={shading} disabled={!buildingId} onChange={e=>setShading(e.target.checked)}/> Estimate structural shading</label>{!buildingId&&<p className="sp-note">Select a mapped building to enable estimated structural shading.</p>}
       <label className="sp-select"><span>Installation priority</span><select value={priority} onChange={e=>setPriority(e.target.value as Priority)}>{PRIORITIES.map(v=><option key={v.id}>{v.id}</option>)}</select></label>
       <button className="sp-advanced-toggle" aria-expanded={advanced} onClick={() => setAdvanced(!advanced)}>Advanced assumptions <span>{advanced ? '−' : '+'}</span></button>
       {advanced && <div className="sp-advanced"><NumberInput label="Installation cost per kWp" value={cost} onChange={setCost} prefix="₹" min={1000} max={250000} step={1000} /><NumberInput label="Electricity tariff per kWh" value={tariff} onChange={setTariff} prefix="₹" min={0} max={100} step={.5} /><NumberInput label="Assumed export rate per kWh" value={exportRate} onChange={setExportRate} prefix="₹" min={0} max={50} step={.5} /><NumberInput label="Grid emissions factor" value={factor} onChange={setFactor} suffix="kg/kWh" min={0} max={3} step={.001} /><NumberInput label="Annual generation target" value={generationTarget} onChange={setGenerationTarget} min={0} max={1000000} suffix="kWh" step={500}/><NumberInput label="Planning horizon" value={horizon} onChange={setHorizon} min={1} max={30} suffix="years"/><p>8 m²/kWp · 75% performance ratio · 1% annual maintenance · no subsidy.</p></div>}
       <div className="sp-updates" role="status"><span className={fresh?"sp-pulse":"sp-status-pending"}/> {busy?"Calculating with Python…":error?"Last calculation failed":result?"Results from Python engines":"Waiting for API"}</div>
      </aside>
      <div className="sp-results">
       <div className="sp-results-nav" role="tablist" aria-label="Analysis section">{([['overview','Energy overview'], ['rooftop','Rooftop map'], ['optimizer','Optimiser'], ['fairshare','FairShare allocation'], ['economics','Economics & impact'], ['risk','Financial risk'], ['seasonal','Seasonal balance'], ['guide','Solar guide'], ['science','Science & calculators']] as const).map(([id, name]) => <button role="tab" aria-selected={section === id} className={section === id ? 'sp-tab-on' : ''} key={id} onClick={() => setSection(id)}>{name}</button>)}</div>
       {error&&<div className="sp-error" role="alert"><b>Could not calculate this scenario.</b><p>{error}</p><p>{result?"Showing the last successful calculation. Adjust the inputs or select another priority.":"Start the SOLARPACT Python API and retry."}</p><button className="sp-small-button" onClick={()=>setRetry(v=>v+1)}>Retry calculation</button></div>}
       {busy&&<p className="sp-busy" role="status">Calculating the scenario using your real Python engines… {result?"Showing the preceding calculation.":""}</p>}
       {section==='rooftop'&&<div className="sp-panel sp-map-panel"><div className="sp-panel-title"><div><h2>Find a rooftop in Bengaluru</h2><p>Cached OpenStreetMap building outlines. Select a footprint to connect mapped footprint geometry to the feasibility engine.</p></div><button className="sp-small-button" onClick={manualMode}>Manual area</button></div><RoofMap selectedId={buildingId} onSelect={selectBuilding}/><p className="sp-note">{buildingId?"Selected building "+buildingId+(result?" · estimated footprint "+fmt(c.totalArea,1)+" m²":""):"No mapped building selected. The manual input remains available."}</p><button className="sp-primary" onClick={()=>setSection('overview')}>View generation <Arrow/></button></div>}
       {!result && !error && <div className="sp-panel sp-loading"><h2>Preparing your first solar scenario</h2><p>Connecting to the local backend. The website never substitutes invented results for a failed API request.</p></div>}
       {result&&<>
       <div className="sp-metric-grid">
       {['overview','rooftop','optimizer'].includes(section) ? <>
        <Metric label="Feasible capacity" value={fmt(c.capacity, 1)} unit="kWp" note={result.assumptions.selected_scenario} />
        <Metric label="Annual generation" value={fmt(c.annual)} unit="kWh" note="Estimated from monthly GHI" />
        <Metric label="Usable rooftop area" value={fmt(c.usableArea)} unit="m²" note={usable + '% of total rooftop'} />
       </> : section === 'fairshare' ? <>
        <Metric label="Participating households" value={fmt(c.count)} note={demands?"Custom household demand":"Example demand dataset"} />
        <Metric label="Monthly solar available" value={fmt(c.avg)} unit="kWh" note="Average estimated month" />
        <Metric label="Allocation efficiency" value={fmt(c.utilization, 1)} unit="%" note="Credits utilised vs generated" />
       </> : <>
        <Metric label="Installation expenditure" value={compactMoney(c.investment)} note="Before subsidies" />
        <Metric label="Estimated annual net savings" value={compactMoney(c.net)} note="After assumed maintenance" />
        <Metric label="Simple payback" value={c.payback !== null ? fmt(c.payback, 1) : '—'} unit={c.payback !== null ? 'yrs' : ''} note="No financing or discounting" />
       </>}
       </div>
       {section === 'overview' && <><div className="sp-panel sp-yield">
        <div className="sp-panel-title"><div><h2>Seasonal generation</h2><p>Monthly generation from cached Bengaluru irradiance and the selected shading model.</p></div><div className="sp-chart-key"><i /> Monthly kWh <span className="sp-loss-label">{c.shadeEnabled?fmt(c.shadeLoss,1)+"% shade loss":"Shading not modelled"}</span></div></div>
        <div className="sp-chart-summary"><strong>{fmt(activeMonth !== null ? c.monthly[activeMonth] : c.avg)}</strong><span>kWh<br /><small>{activeMonth !== null ? MONTHS[activeMonth] + ' estimate' : 'Average month'}</small></span></div>
        <div className="sp-chart" aria-label="Monthly solar generation chart"><div className="sp-chart-grid">{[1, .75, .5, .25, 0].map((part, i) => <div key={i}><span>{fmt(maxMonth * part)}</span><i /></div>)}</div><div className="sp-bars">{c.monthly.map((v, i) => <button title={MONTHS[i] + ': ' + fmt(v) + ' kWh'} aria-label={MONTHS[i] + ': ' + fmt(v) + ' kilowatt hours'} key={i} onMouseEnter={() => setActiveMonth(i)} onMouseLeave={() => setActiveMonth(null)} onFocus={() => setActiveMonth(i)} onBlur={() => setActiveMonth(null)} onClick={() => setActiveMonth(i)} className={activeMonth === i ? 'sp-bar-active' : ''}><span className="sp-bar-track"><span style={{
                        height: Math.max(0, v / maxMonth * 100) + '%'
                      }} /></span><span className="sp-bar-label">{MONTHS[i]}</span></button>)}</div></div>
       </div>
       <div className="sp-constraint-strip"><div><span>Unshaded annual generation</span><strong>{fmt(c.unshaded)} kWh</strong></div><div><span>Estimated structural shading loss</span><strong>{fmt(c.shadeKwh)} kWh</strong></div><div><span>Budget capacity ceiling</span><strong>{fmt(budget / cost, 1)} kWp</strong></div></div>
       <div className="sp-summary-row">
        <div className="sp-panel sp-roof-panel"><h3>Rooftop utilisation</h3><div className="sp-roof-preview"><div className="sp-roof-panel-grid">{Array.from({
                      length: 30
                    }, (_, i) => <i key={i} className={i < Math.round((c.maxCapacity > 0 ? c.capacity / c.maxCapacity : 0) * 30) ? 'sp-roof-on' : ''} />)}</div><div><strong>{fmt(c.usableArea)} <small>m²</small></strong><span>Usable area</span><p>Conceptual panel layout · not surveyed geometry.</p></div></div></div>
        <div className="sp-panel sp-next"><span className="sp-next-icon">◎</span><h3>Energy is better shared.</h3><p>Compare how credits are distributed across households.</p><button onClick={() => setSection('fairshare')}>Explore FairShare <Arrow /></button></div>
       </div><div className="sp-panel sp-shading-note"><h3>Structural shading model</h3><p>{c.shadingModel}. {c.shadeEnabled?"Estimated monthly shade from nearby buildings; not a surveyed obstruction study.":"Select a building and enable shading to model structural losses."}</p><button className="sp-small-button" onClick={()=>setSection('rooftop')}>Select rooftop</button> <button className="sp-small-button" onClick={()=>setSection('optimizer')}>Compare installation priorities</button></div></>}
       {section==='optimizer'&&<div className="sp-panel sp-optimizer"><div className="sp-panel-title"><div><h2>Choose an installation priority</h2><p>Calculated by the actual budget optimiser. Each candidate uses the same rooftop and budget constraints.</p></div></div><div className="sp-optimizer-grid">{PRIORITIES.map(p=>{const v=c.optimizer?.[p.key];return <div className={'sp-optimizer-card '+(priority===p.id?'sp-optimizer-active':'')} key={p.id}><span>{p.id}</span><p>{p.description}</p>{v?<><strong>{fmt(v.capacity_kw,1)} <small>kWp</small></strong><b>{money(v.investment_inr)}</b><small>Investment</small><b>{fmt(v.annual_generation_kwh)} kWh</b><small>Annual generation</small><b>{money(v.horizon_net_benefit_inr)}</b><small>Pooled-demand horizon benefit</small><button className="sp-small-button" disabled={priority===p.id} onClick={()=>setPriority(p.id)}>{priority===p.id?"Selected":"Use priority"}</button></>:<p>Unavailable under your constraints.</p>}</div>})}</div>{(c.optimizer?.warnings??[]).map((w:string,i:number)=><p className="sp-note" key={i}>{w}</p>)}<p className="sp-note">Optimisation estimates pooled demand and does not incorporate individual credit constraints, subsidies or financing. Final finance is reconciled separately.</p></div>}
       {section === 'fairshare' && <div className="sp-panel sp-allocation">
        <div className="sp-panel-title"><div><h2>FairShare allocation</h2><p>Model household-level credits for the same community installation.</p></div><button className="sp-small-button" disabled={!fresh} onClick={download}>Export CSV ↓</button></div>
        <div className="sp-strategy" aria-label="Allocation strategy">{STRATEGIES.map(s => <button key={s.id} aria-pressed={strategy === s.id} className={strategy === s.id ? 'sp-strategy-on' : ''} onClick={() => setStrategy(s.id)}>{s.label}</button>)}</div>
        {strategy === 'smart' && <Range label="Demand weighting" value={mix} min={0} max={100} onChange={setMix} display={mix + '%'} />}
        <div className="sp-allocation-stats"><div><span>Community monthly demand</span><strong>{fmt(c.demand/12)} kWh</strong></div><div><span>Monthly gross credits</span><strong>{money(c.gross / 12)}</strong></div><div><span>Monthly unused solar</span><strong>{fmt((c.annual - c.used) / 12)} kWh</strong></div></div>
        <div className="sp-util-bar"><span style={{
                width: c.utilization + '%'
              }} /></div>
        <div className="sp-table-wrap"><table><thead><tr><th>Household</th><th>Demand</th><th>Allocated</th><th>Utilised</th><th>Monthly savings</th></tr></thead><tbody>{c.households.slice(0, showAll ? c.count : 6).map(h => <tr key={h.id}><td><b><span className="sp-house-icon">⌂</span>{h.id}</b></td><td>{fmt(h.demand)} kWh</td><td>{fmt(h.allocation, 1)} kWh</td><td><div className="sp-cell-usage"><span>{fmt(h.used, 1)} kWh</span><i><b style={{
                            width: Math.min(100, (h.demand>0?h.used / h.demand * 100:0)) + '%'
                          }} /></i></div></td><td><b>{money(h.saving)}</b></td></tr>)}</tbody></table></div>
        <button className="sp-show-all" onClick={() => setShowAll(!showAll)}>{showAll ? 'Show fewer' : 'Show all '+c.count+' households'} {showAll ? '−' : '+'}</button>
        <p className="sp-note">Allocation is simulated. Credits are capped by household demand; unused energy is not automatically redistributed. Actual VNM arrangements require regulatory eligibility and utility approval.</p>
       </div>}
       {section === 'economics' && <><div className="sp-panel sp-finance">
        <div className="sp-panel-title"><div><h2>Investment & savings</h2><p>Indicative economics using allocation-adjusted, modelled credits.</p></div></div><div className="sp-breakdown"><div><span>Annual gross savings</span><b>{money(c.gross)}</b></div><div><span>Annual maintenance (1%)</span><b>−{money(c.maintenance)}</b></div><div><span>Annual net savings</span><b>{money(c.net)}</b></div></div>
        <h3>Shared vs standalone investment</h3><p className="sp-note">Capacity and investment per household from the Python community comparison. Different capacities are not a like-for-like comparison.</p>
        {c.shared&&c.individual&&<div className="sp-compare"><div><span>Shared / household</span><strong>{compactMoney(c.shared.investment_per_household_inr)}</strong><small>{fmt(c.shared.capacity_per_household_kw,2)} kWp / household</small><i><span style={{width:Math.min(100,c.shared.capacity_per_household_kw/Math.max(.01,c.individual.capacity_per_household_kw,c.shared.capacity_per_household_kw)*100)+'%'}}/></i></div><div><span>Individual system</span><strong>{compactMoney(c.individual.investment_per_household_inr)}</strong><small>{fmt(c.individual.capacity_per_household_kw,2)} kWp / household</small><i><span style={{width:Math.min(100,c.individual.capacity_per_household_kw/Math.max(.01,c.individual.capacity_per_household_kw,c.shared.capacity_per_household_kw)*100)+'%'}}/></i></div></div>}
       </div><div className="sp-panel sp-billing"><div className="sp-panel-title"><div><h2>Illustrative billing pathways</h2><p>Separate hypothetical pooled-demand scenarios, calculated by the Python financial engine. These are not additive to FairShare savings.</p></div></div>
       {([['self_consumption','Self-consumption','Pooled local usage'],['grid_export','Grid export','Compensated surplus assumption'],['virtual_net_metering','Simulated virtual net metering','Hypothetical pooled credits']] as const).map(([key,label,note])=><div className={'sp-billing-row '+(key==='virtual_net_metering'?'sp-billing-highlight':'')} key={key}><div><b>{label}</b><small>{note}</small></div><strong>{money(c.scenarios?.[key]?.annual_gross_savings_inr)}<small>/yr</small></strong></div>)}
       <p className="sp-note">Actual compensation and shared-energy eligibility require independent regulatory and utility verification.</p></div><div className="sp-panel sp-impact"><span className="sp-impact-label">CLIMATE IMPACT</span><strong>{fmt(c.carbon, 1)}<small> t CO₂</small></strong><p>Potential annual avoided operational grid emissions. Assumes generated solar electricity displaces grid electricity; not measured or lifecycle emissions.</p></div></>}
       </>}
       {section==='rooftop'&&<RoofExplanation result={fresh?result:null}/>} {['overview','guide','economics'].includes(section)&&result&&<PlanTools result={result} fresh={fresh} tariff={tariff}/>} {section==='science'&&<Science result={result} mode="learn"/>}{section==='risk'&&<Science result={result} mode="risk"/>}{section==='seasonal'&&<Science result={result} mode="seasonal"/>}{section==='guide'&&<><section className="sp-panel"><h2>Start your solar journey</h2><p>1. Enter your electricity use below or use the example data. 2. Select a roof and budget. 3. Compare plans. 4. Review fairness and risks before saving your report.</p><div className="science-buttons">{(['rooftop','optimizer','fairshare','risk','economics'] as ('rooftop'|'optimizer'|'fairshare'|'risk'|'economics')[]).map((x,i)=><button key={x} className="sp-small-button" onClick={()=>setSection(x)}>{['Choose roof','Compare plans','Share energy','Check risks','Review costs'][i]}</button>)}</div></section><BillScan onApply={v=>setDemands(old=>old?[v,...old.slice(1)]:[v])}/><SolarGuide result={result} navigate={setSection}/></>}
       <details className="sp-method"><summary>Data sources and model limitations</summary><p>Connected to the repository's Python calculation engines through FastAPI. Cached Bengaluru NASA POWER irradiance and OpenStreetMap footprints are used; household electricity demand is user-entered or synthetic example data. Structural shading is modelled only for selected footprints with estimated building heights. Tariffs, costs, credit pathways and avoided emissions are assumptions, not measured outcomes. No subsidy is assumed. This is preliminary decision support, not a professional site survey.</p></details>
      </div>
     </div>
   </section>
   <footer className="sp-footer"><div><Mark light /><p>Shared solar. Shared opportunity.</p></div><div><span>TEAM HELIO X</span><b>CODE4CLIMATE 2026</b><small>CHRIST University, Bengaluru</small></div><div><span>PRELIMINARY DECISION SUPPORT</span><small>Estimates are illustrative, not certified engineering or financial advice.</small></div></footer>
 </div>;
};