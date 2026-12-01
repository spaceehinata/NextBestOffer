import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LayoutDashboard, UsersRound, ChartNoAxesCombined, Database, FlaskConical, Bot,
  Moon, Sun, Languages, ArrowUpRight, Search, Download, Play, Copy, Check, TrendingUp, Sparkles,
  ShieldCheck, Menu, X, Activity, Target, Layers3, Zap, ArrowRight, RefreshCw, Terminal,
  BarChart3, Info, CalendarRange, CircleHelp, WandSparkles, LockKeyhole,
  ChevronDown, Gauge, CheckCircle2, AlertCircle, CircleDot, Command
} from 'lucide-react'
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
  BarChart, Bar, Cell, PieChart, Pie, Legend
} from 'recharts'
import { messages, localizedProduct, localizedSegment, localizedCategory, localizedContext } from './i18n'
import './styles.css'

const NAV = [
  ['overview', LayoutDashboard], ['recommender', UsersRound], ['evaluation', ChartNoAxesCombined],
  ['sql', Database], ['experiment', FlaskConical], ['ai', Bot]
]
const PALETTE = ['#8B6CF5', '#31D6D1', '#FDAD78', '#5A9CF9', '#DB82F0', '#F3CC72', '#60D8A8']
const API = async (path, options = {}) => {
  const response = await fetch(`/api${path}`, { headers: { 'Content-Type': 'application/json' }, ...options })
  const result = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : `API ${response.status}`)
  return result
}
const fmt = (value, places = 0) => Number(value ?? 0).toLocaleString('en-US', { maximumFractionDigits: places, minimumFractionDigits: places })
const pct = (value, places = 1) => `${(Number(value || 0) * 100).toFixed(places)}%`
const downloadText = (filename, text, type = 'text/plain') => {
  const file = new Blob([text], { type: `${type};charset=utf-8` })
  const url = URL.createObjectURL(file)
  const a = document.createElement('a'); a.href = url; a.download = filename; a.click()
  setTimeout(() => URL.revokeObjectURL(url), 500)
}
const csvCell = v => `"${String(v ?? '').replaceAll('"', '""')}"`
const csv = rows => rows.length ? [Object.keys(rows[0]).map(csvCell).join(','), ...rows.map(r => Object.values(r).map(csvCell).join(','))].join('\n') : ''
const fade = { initial: { opacity: 0, y: 14 }, animate: { opacity: 1, y: 0 }, exit: { opacity: 0, y: -8 }, transition: { duration: 0.35 } }

function useRemote(path, deps = []) {
  const [state, setState] = useState({ data: null, error: '', loading: true })
  useEffect(() => {
    let cancelled = false
    setState(prev => ({ ...prev, loading: true, error: '' }))
    API(path).then(data => { if (!cancelled) setState({ data, error: '', loading: false }) })
      .catch(error => { if (!cancelled) setState({ data: null, error: error.message, loading: false }) })
    return () => { cancelled = true }
  }, deps)
  return state
}

function Panel({ children, className = '', ...props }) { return <div className={`panel ${className}`} {...props}>{children}</div> }
function SectionHead({ title, subtitle, extra }) { return <div className="section-head"><div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>{extra}</div> }
function Pill({ children, color = 'violet' }) { return <span className={`pill pill-${color}`}><span className="pill-dot"/>{children}</span> }
function Loading({ t }) { return <div className="loading-state"><span className="loading-orb"/><h3>{t('loading')}</h3><div className="loading-bars"><span/><span/><span/></div></div> }
function ErrorState({ message, t, retry }) { return <Panel className="error-state"><AlertCircle size={28}/><h3>{t('backendError')}</h3><p>{message}</p><button className="btn btn-primary" onClick={retry}><RefreshCw size={16}/>{t('refresh')}</button></Panel> }
function Kpi({ icon: Icon, label, value, description, color = 'purple' }) { return <motion.div whileHover={{ y: -4 }} className={`kpi kpi-${color}`}><div className="kpi-top"><span>{label}</span><div className="kpi-icon"><Icon size={19}/></div></div><strong>{value}</strong><span className="kpi-meta">{description}</span><span className="kpi-corner"/></motion.div> }
function PercentBar({ value, color = '#8b6cf5' }) { return <div className="percent-track"><motion.div className="percent-fill" initial={{ width: 0 }} animate={{ width: `${Math.min(Number(value) * 100, 100)}%` }} transition={{ duration: .8, ease: 'easeOut' }} style={{ background: color }}/></div> }
function ChartTip({ active, payload, label, lang }) { if (!active || !payload?.length) return null; return <div className="chart-tooltip"><strong>{label}</strong>{payload.map((item, i) => <span key={i}><i style={{background: item.color}}/>{item.name}: {fmt(item.value,1)}</span>)}</div> }
function PageHeading({ icon: Icon, title, subtitle, tag }) { return <div className="page-title"><div className="page-title-icon"><Icon size={23}/></div><div><div className="eyebrow">{tag || 'NEXTBESTOFFER / STUDIO'}</div><h1>{title}</h1><p>{subtitle}</p></div></div> }

function Overview({ t, lang, navigate }) {
  const { data, error, loading } = useRemote('/overview', [])
  if (loading) return <Loading t={t}/>
  if (error) return <ErrorState message={error} t={t} retry={() => window.location.reload()}/>
  const report = data.report
  const timeline = data.timeline.map(x => ({...x, period: x.period.slice(2)}))
  const topProducts = data.products.slice(0, 7).reverse().map(p => ({...p, label: localizedProduct(p.product_id, p.product_name, lang)}))
  const pieData = Object.entries(data.products.reduce((acc, p) => (acc[p.category] = (acc[p.category] || 0) + p.exposures, acc), {})).map(([name,value]) => ({name: localizedCategory(name, lang), value}))
  return <motion.div {...fade}>
    <section className="hero"><div className="hero-noise"/><div className="hero-copy"><div className="hero-kicker"><span className="s-dot"/>{t('heroEyebrow')}</div><h1>{t('overviewTitle')}</h1><p>{t('overviewIntro')}</p><div className="hero-actions"><button className="btn btn-white" onClick={() => navigate('recommender')}>{t('explore')}<ArrowUpRight size={17}/></button><button className="btn btn-glass" onClick={() => navigate('evaluation')}>{t('exploreModel')}<ArrowRight size={16}/></button></div></div><div className="hero-art" aria-hidden="true"><span className="orbit orbit-1"/><span className="orbit orbit-2"/><span className="orbit orbit-3"/><span className="planet planet-main"><Sparkles size={36}/></span><span className="planet planet-small a"/><span className="planet planet-small b"/><span className="hero-spark one"/><span className="hero-spark two"/></div></section>
    <div className="kpi-grid"><Kpi icon={UsersRound} color="purple" label={t('customers')} value={fmt(report.customer_count)} description={t('allSynthetic')}/><Kpi icon={Layers3} color="teal" label={t('products')} value={fmt(report.product_count)} description={t('allSynthetic')}/><Kpi icon={Database} color="orange" label={t('training')} value={fmt(report.train_events)} description={t('trainCutoff') + ': '+ report.cutoff_date}/><Kpi icon={Activity} color="blue" label={t('holdout')} value={fmt(report.test_events)} description={t('accepted') + ': '+fmt(data.total_accepted)}/></div>
    <div className="dashboard-row">
      <Panel className="chart-panel wide"><SectionHead title={t('trendTitle')} subtitle={t('trendSubtitle')} extra={<Pill color="teal">{t('allSynthetic')}</Pill>}/><div className="chart-area"><ResponsiveContainer width="100%" height="100%"><AreaChart data={timeline} margin={{top:15,right:10,left:-15,bottom:0}}><defs><linearGradient id="areaExposure" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#8872ff" stopOpacity={.37}/><stop offset="98%" stopColor="#8872ff" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="var(--grid)" vertical={false} strokeDasharray="5 6"/><XAxis dataKey="period" tickLine={false} axisLine={false} tick={{fill:'var(--muted)',fontSize:11}}/><YAxis tickLine={false} axisLine={false} tick={{fill:'var(--muted)',fontSize:11}}/><Tooltip content={<ChartTip/>}/><Area type="monotone" name={t('training')} dataKey="exposures" stroke="#8872FF" strokeWidth={3} fill="url(#areaExposure)"/><Area type="monotone" name={t('accepted')} dataKey="accepted" stroke="#29CFC3" strokeWidth={2} fill="transparent"/></AreaChart></ResponsiveContainer></div><div className="chart-legend"><span><i className="legend-line purple"/>{lang==='ka'?'შეთავაზებები':'Exposures'}</span><span><i className="legend-line teal"/>{t('accepted')}</span></div></Panel>
      <Panel className="chart-panel donut-panel"><SectionHead title={t('about')} subtitle={lang==='ka'?'შეთავაზებების განაწილება კატეგორიებით':'Offer exposure mix'}/><div className="donut-wrap"><ResponsiveContainer height="100%" width="100%"><PieChart><Pie data={pieData} dataKey="value" nameKey="name" innerRadius="68%" outerRadius="91%" paddingAngle={4} stroke="none" startAngle={90} endAngle={-270}>{pieData.map((x,i)=><Cell key={x.name} fill={PALETTE[i % PALETTE.length]}/>)}</Pie><Tooltip content={<ChartTip/>}/></PieChart></ResponsiveContainer><div className="donut-center"><strong>{fmt(report.product_count)}</strong><span>{t('products')}</span></div></div><div className="donut-legend">{pieData.map((item,i)=><div key={item.name}><i style={{background:PALETTE[i%PALETTE.length]}}/><span>{item.name}</span><b>{fmt(item.value)}</b></div>)}</div></Panel>
    </div>
    <div className="dashboard-row bottom-row"><Panel className="chart-panel wide"><SectionHead title={t('acceptanceTitle')} subtitle={t('acceptanceSubtitle')}/><div className="product-bars">{topProducts.map((p,i)=><div className="product-bar-row" key={p.product_id}><span title={p.label}>{p.label}</span><div className="pbar-track"><motion.div initial={{width:0}} whileInView={{width: `${Math.max(p.acceptance_pct,1)}%`}} viewport={{once:true}} transition={{duration:.75,delay:i*.05}} style={{background: PALETTE[i%PALETTE.length]}}/></div><b>{p.acceptance_pct.toFixed(1)}%</b></div>)}</div></Panel><Panel className="chart-panel"><SectionHead title={t('segmentTitle')} subtitle={t('segmentSubtitle')}/><div className="segment-bars">{data.segments.map((s,i)=><div key={s.segment} className="segment-row"><div><span>{localizedSegment(s.segment, lang)}</span><b>{s.acceptance_pct}%</b></div><div className="segment-track"><motion.span initial={{width:0}} whileInView={{width:`${s.acceptance_pct}%`}} viewport={{once:true}} transition={{duration:.7,delay:i*.07}}/></div></div>)}</div></Panel></div>
    <section className="workflow"><SectionHead title={t('workflow')}/><div className="workflow-grid">{[[Database,t('step1')],[Layers3,t('step2')],[Target,t('step3')],[ChartNoAxesCombined,t('step4')]].map(([Icon,label],i)=><div key={i} className="workflow-step"><span className="workflow-num">0{i+1}</span><div className="workflow-icon"><Icon size={21}/></div><strong>{label}</strong>{i<3 && <ArrowRight className="workflow-arrow" size={18}/>}</div>)}</div></section>
  </motion.div>
}

function Recommender({ t, lang }) {
  const [query, setQuery] = useState('C00009'), [selected, setSelected] = useState('C00009')
  const [k, setK] = useState(3), [objective, setObjective] = useState('response')
  const [open, setOpen] = useState(false)
  const customers = useRemote(`/customers?search=${encodeURIComponent(query)}&limit=80`, [query])
  const details = useRemote(`/customer/${encodeURIComponent(selected)}?top_k=${k}&objective=${objective}`, [selected,k,objective])
  const pick = (value) => { setSelected(value); setQuery(value); setOpen(false) }
  if (details.loading && !details.data) return <Loading t={t}/>
  if (details.error) return <ErrorState message={details.error} t={t} retry={()=>pick('C00009')}/>
  const { customer, recommendations, eligible_count } = details.data || {customer:{},recommendations:[],eligible_count:0}
  return <motion.div {...fade}><PageHeading icon={Target} title={t('recommenderTitle')} subtitle={t('recommenderSubtitle')}/>
    <div className="recommender-layout"><Panel className="customer-settings"><div className="panel-eyebrow">{t('selectCustomer')}</div><div className="customer-search"><Search size={18}/><input aria-label={t('findCustomer')} value={query} onChange={e=>{setQuery(e.target.value);setOpen(true)}} onFocus={()=>setOpen(true)} placeholder={t('findCustomer')}/><button aria-label="show customers" onClick={()=>setOpen(x=>!x)}><ChevronDown size={17}/></button></div>{open && <div className="customer-results">{(customers.data?.customers||[]).map(c=><button key={c.customer_id} onClick={()=>pick(c.customer_id)}><span>{c.customer_id}</span><small>{localizedSegment(c.segment,lang)}</small></button>)}</div>}
      <div className="customer-avatar"><span><UsersRound size={27}/></span><strong>{selected}</strong><Pill color="teal">{localizedSegment(customer.segment,lang)}</Pill></div>
      <div className="customer-data"><div><span>{t('income')}</span><b>{fmt(customer.monthly_income_gel)} ₾</b></div><div><span>{t('visits')}</span><b>{fmt(customer.digital_sessions_30d)}</b></div><div><span>{t('savings')}</span><b>{fmt(customer.monthly_savings_gel)} ₾</b></div><div><span>{t('risk')}</span><b>{t(customer.risk_band) || customer.risk_band}</b></div></div>
      <div className="divider"/><div className="field-label">{t('topK')} <strong>{k}</strong></div><input className="range" type="range" min="1" max="7" step="1" value={k} onChange={e=>setK(+e.target.value)}/><div className="range-ends"><span>1</span><span>7</span></div>
      <div className="field-label">{t('ranking')}</div><div className="choice-column"><button className={objective==='response'?'choice selected':'choice'} onClick={()=>setObjective('response')}><CircleDot size={17}/>{t('byResponse')}</button><button className={objective==='value'?'choice selected':'choice'} onClick={()=>setObjective('value')}><Gauge size={17}/>{t('byValue')}</button></div>
    </Panel>
    <div className="result-column"><Panel className="recommendation-top"><div><span className="panel-eyebrow">PERSONALIZATION / TOP-N</span><h2>{t('recommendations')}</h2><p>{t('showing')} {recommendations.length} {t('of')} {eligible_count} {t('eligible')}</p></div><button className="btn btn-secondary" disabled={!recommendations.length} onClick={()=>downloadText(`recommendations_${selected}.csv`,csv(recommendations),'text/csv')}><Download size={16}/><span>{t('exportCSV')}</span></button></Panel>
      <AnimatePresence mode="popLayout">{recommendations.map((rec, index) => <motion.div layout key={rec.product_id} initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} exit={{opacity:0,scale:.98}} transition={{delay:index*.075}} className="recommendation-card"><div className="recommendation-left"><span className="rank-tag">#{String(index+1).padStart(2,'0')}</span><span className="rec-category">{localizedCategory(rec.category,lang)}</span><h3>{localizedProduct(rec.product_id,rec.product_name,lang)}</h3><p>{localizedProduct(rec.product_id,rec.description,lang,true)}</p><div className="rec-explain"><Sparkles size={15}/><span>{t('modelContext')}: {localizedContext(rec.why,lang)}</span></div></div><div className="recommendation-right"><small>{t('byResponse')}</small><strong>{pct(rec.score)}</strong><PercentBar value={rec.score} color={PALETTE[index%PALETTE.length]}/>{objective==='value' && <div className="value-index">{t('byValue')}: <b>{fmt(rec.expected_value_index,3)}</b></div>}</div></motion.div>)}</AnimatePresence>
      {!recommendations.length && <Panel className="empty"><Info size={22}/>{t('noProducts')}</Panel>}
      <div className="info-strip"><Info size={18}/><p>{t('valueHint')}</p></div>
    </div></div>
  </motion.div>
}

function Evaluation({ t, lang }) {
  const {data,loading,error} = useRemote('/evaluation',[])
  if (loading) return <Loading t={t}/>
  if (error) return <ErrorState message={error} t={t} retry={()=>window.location.reload()}/>
  const {report, coefficients} = data
  const comparison = [{metric:t('auc'),model:report.model.roc_auc,baseline:report.baseline.roc_auc}, {metric:'AP',model:report.model.average_precision,baseline:report.baseline.average_precision},{metric:'NDCG@3',model:report.model.ndcg_at_3,baseline:report.baseline.ndcg_at_3},{metric:'HitRate@3',model:report.model.hit_rate_at_3,baseline:report.baseline.hit_rate_at_3}]
  const segData = report.segments.map(s=>({name:localizedSegment(s.segment,lang), observed: +(s.observed_acceptance_rate*100).toFixed(1), predicted:+(s.average_predicted_probability*100).toFixed(1)}))
  return <motion.div {...fade}><PageHeading icon={ChartNoAxesCombined} title={t('modelTitle')} subtitle={t('modelSubtitle')}/><div className="kpi-grid"><Kpi icon={Target} label={t('auc')} value={fmt(report.model.roc_auc,3)} description={`${(report.model.roc_auc-report.baseline.roc_auc)>0?'+':''}${fmt(report.model.roc_auc-report.baseline.roc_auc,3)} vs baseline`} color="purple"/><Kpi icon={TrendingUp} label={t('ap')} value={fmt(report.model.average_precision,3)} description={`+${fmt(report.model.average_precision-report.baseline.average_precision,3)} vs baseline`} color="teal"/><Kpi icon={Gauge} label={t('ndcg')} value={fmt(report.model.ndcg_at_3,3)} description={t('allSynthetic')} color="blue"/><Kpi icon={ShieldCheck} label={t('brier')} value={fmt(report.model.brier_score,3)} description={t('higherBetter')} color="orange"/></div>
    <div className="dashboard-row"><Panel className="chart-panel wide"><SectionHead title={t('comparisonTitle')} subtitle={t('higherBetter')}/><div className="chart-area"><ResponsiveContainer height="100%" width="100%"><BarChart data={comparison} margin={{left:-12,top:8,right:10}}><CartesianGrid vertical={false} stroke="var(--grid)" strokeDasharray="4 5"/><XAxis dataKey="metric" tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><YAxis domain={[0,1]} tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><Tooltip content={<ChartTip/>}/><Bar name={t('model')} dataKey="model" fill="#8B6CF5" radius={[6,6,0,0]} maxBarSize={35}/><Bar name={t('baseline')} dataKey="baseline" fill="#31D6D1" radius={[6,6,0,0]} maxBarSize={35}/></BarChart></ResponsiveContainer></div><div className="chart-legend"><span><i className="legend-line purple"/>{t('model')}</span><span><i className="legend-line teal"/>{t('baseline')}</span></div></Panel><Panel className="chart-panel"><SectionHead title={t('calibrationTitle')}/><div className="segments-comparison">{segData.map((s,i)=><div key={s.name}><span>{s.name}</span><div className="two-track"><span style={{width:`${s.observed}%`,background:'#8b6cf5'}}/><span style={{width:`${s.predicted}%`,background:'#31d6d1'}}/></div><small>{s.observed}% / {s.predicted}%</small></div>)}</div><div className="chart-legend"><span><i className="legend-line purple"/>{t('observed')}</span><span><i className="legend-line teal"/>{t('predicted')}</span></div></Panel></div>
    <div className="dashboard-row bottom-row"><Panel className="chart-panel wide"><SectionHead title={t('coefficients')} subtitle={t('coefNote')}/><div className="coef-grid">{coefficients.slice(0,10).map(c=><div key={c.feature} className="coef-row"><span title={c.feature}>{c.feature.replace(/^(continuous__|categorical__)/,'')}</span><div className="coef-track"><span style={{width:`${Math.min(100,c.magnitude/(coefficients[0]?.magnitude||1)*100)}%`,background:c.coefficient>=0?'#31d6d1':'#f4a182'}}/></div><b>{c.coefficient>=0?'+':''}{c.coefficient.toFixed(2)}</b></div>)}</div></Panel><Panel className="evaluation-note"><ShieldCheck size={27}/><h3>{lang==='ka'?'მნიშვნელოვანი შეზღუდვა':'Important limitation'}</h3><p>{t('evaluationCaveat')}</p><button className="btn btn-secondary" onClick={()=>downloadText('metrics.json',JSON.stringify(report,null,2),'application/json')}><Download size={16}/>JSON</button></Panel></div>
  </motion.div>
}

function SQLPage({t,lang}) {
  const {data,loading,error} = useRemote('/sql/examples',[])
  const [example,setExample] = useState('acceptance_segment'), [query,setQuery] = useState(''), [output,setOutput] = useState(null), [issue,setIssue] = useState(''),[busy,setBusy] = useState(false)
  useEffect(()=>{if(data?.examples) setQuery(data.examples[example]||'')},[data,example])
  const keys = [['acceptance_segment','query1'],['products','query2'],['train_holdout','query3'],['activity','query4']]
  const run = async () => {setBusy(true);setIssue('');try{setOutput(await API('/sql/query',{method:'POST',body:JSON.stringify({query})}))}catch(e){setIssue(e.message);setOutput(null)}finally{setBusy(false)}}
  return <motion.div {...fade}><PageHeading icon={Database} title={t('sqlTitle')} subtitle={t('sqlSubtitle')}/>{loading?<Loading t={t}/>:error?<ErrorState message={error} t={t} retry={()=>window.location.reload()}/>:<><Panel className="sql-editor"><div className="editor-toolbar"><div className="editor-lights"><span/><span/><span/></div><span><Terminal size={16}/>banking_demo.sqlite</span><Pill color="teal"><LockKeyhole size={12}/>{t('readOnly')}</Pill></div><div className="editor-content"><label>{t('example')}</label><select className="input-select" value={example} onChange={e=>setExample(e.target.value)}>{keys.map(([id,label])=><option key={id} value={id}>{t(label)}</option>)}</select><label>{t('query')}</label><textarea spellCheck="false" value={query} onChange={e=>setQuery(e.target.value)}/><div className="editor-actions"><span>{data.tables.join(' · ')}</span><button disabled={busy} className="btn btn-primary" onClick={run}><Play size={15}/>{busy?'...':t('runQuery')}</button></div></div></Panel><Panel className="sql-results"><SectionHead title={t('queryResults')} subtitle={output?`${output.row_count} ${t('rows')}`:''}/>{issue && <div className="inline-error">{issue}</div>}{output?<><div className="table-wrap"><table><thead><tr>{output.columns.map((c,i)=><th key={i}>{c}</th>)}</tr></thead><tbody>{output.rows.map((row,i)=><tr key={i}>{row.map((cell,j)=><td key={j}>{String(cell??'')}</td>)}</tr>)}</tbody></table></div>{output.truncated&&<p className="muted">{t('truncated')}</p>}<button className="btn btn-secondary" onClick={()=>downloadText('sql_results.csv',[output.columns.map(csvCell).join(','),...output.rows.map(row=>row.map(csvCell).join(','))].join('\n'),'text/csv')}><Download size={15}/>CSV</button></>:!issue&&<div className="empty-result"><Database size={34}/><p>{t('noResults')}</p></div>}</Panel></>}</motion.div>
}

function Experiment({t,lang}) {
  const [n,setN] = useState(1800), [base,setBase] = useState(20),[lift,setLift] = useState(10),[seed,setSeed] = useState(25)
  const [result,setResult] = useState(null),[busy,setBusy] = useState(false),[err,setErr] = useState('')
  const simulate = async () => {setBusy(true);setErr('');try{setResult(await API('/experiment',{method:'POST',body:JSON.stringify({n_per_arm:n,baseline_rate:base/100,relative_lift:lift/100,seed})}))}catch(e){setErr(e.message)}finally{setBusy(false)}}
  useEffect(()=>{simulate()},[])
  const chart = result ? [{name:t('control'),response:result.observed_control*100},{name:t('treatment'),response:result.observed_treatment*100}] : []
  return <motion.div {...fade}><PageHeading icon={FlaskConical} title={t('experimentTitle')} subtitle={t('experimentSubtitle')}/><div className="notice"><Info size={17}/>{t('experimentWarning')}</div><div className="experiment-layout"><Panel className="experiment-settings"><h3>{lang==='ka'?'ექსპერიმენტის პარამეტრები':'Experiment settings'}</h3>{[[t('sampleSize'),n,setN,300,8000,100,''],[t('baseRate'),base,setBase,5,50,1,'%'],[t('effect'),lift,setLift,-20,40,1,'%']].map(([label,val,set,min,max,step,suffix])=><div className="slider-field" key={label}><div><span>{label}</span><b>{val}{suffix}</b></div><input className="range" type="range" min={min} max={max} step={step} value={val} onChange={e=>set(+e.target.value)}/></div>)}<label className="field-label">{t('seed')}</label><input className="simple-input" type="number" min="1" max="999999" value={seed} onChange={e=>setSeed(Math.max(1,Number(e.target.value)||1))}/><button className="btn btn-primary block" onClick={simulate} disabled={busy}><Play size={16}/>{t('runSimulation')}</button></Panel><div className="experiment-result">{result?<><div className="experiment-metrics"><Kpi color="purple" icon={UsersRound} label={t('control')} value={pct(result.observed_control)}/><Kpi color="teal" icon={Activity} label={t('treatment')} value={pct(result.observed_treatment)}/><Kpi color="orange" icon={TrendingUp} label={t('difference')} value={`${(result.absolute_difference*100).toFixed(2)} pp`}/><Kpi color="blue" icon={Gauge} label={t('pValue')} value={result.two_sided_p_value.toFixed(4)}/></div><Panel className="chart-panel"><SectionHead title={t('confidence')} subtitle={`[${(result.ci_lower*100).toFixed(2)}, ${(result.ci_upper*100).toFixed(2)}] ${t('percentagePoints')}`}/><div className="chart-area short"><ResponsiveContainer width="100%" height="100%"><BarChart data={chart} margin={{top:15,left:0,right:20,bottom:0}}><CartesianGrid stroke="var(--grid)" vertical={false}/><XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill:'var(--muted)'}}/><YAxis tickFormatter={v=>`${v}%`} axisLine={false} tickLine={false} tick={{fill:'var(--muted)'}}/><Tooltip content={<ChartTip/>}/><Bar dataKey="response" name={t('response')} radius={[8,8,0,0]} maxBarSize={100}>{chart.map((s,i)=><Cell key={i} fill={PALETTE[i]}/>)}</Bar></BarChart></ResponsiveContainer></div></Panel></>:busy?<Loading t={t}/>:null}{err&&<div className="inline-error">{err}</div>}</div></div></motion.div>
}

function AIPage({t,lang}) {
  const [task,setTask] = useState('compare'),[prompt,setPrompt] = useState(''),[error,setError] = useState(''),[busy,setBusy] = useState(false),[copied,setCopied]=useState(false)
  const options = [['compare','taskCompare'],['test','taskTest'],['segments','taskSegments'],['agent','taskAgent']]
  const make = async () => {setBusy(true);setError('');try{const d=await API(`/prompt?task=${task}&lang=${lang}`);setPrompt(d.prompt)}catch(e){setError(e.message)}finally{setBusy(false)}}
  useEffect(()=>{make()},[task,lang])
  const copy = async () => {await navigator.clipboard.writeText(prompt);setCopied(true);setTimeout(()=>setCopied(false),1500)}
  return <motion.div {...fade}><PageHeading icon={Bot} title={t('aiTitle')} subtitle={t('aiSubtitle')}/><div className="ai-layout"><Panel className="ai-config"><div className="panel-eyebrow">{t('chooseTask')}</div><div className="task-grid">{options.map(([id,key])=><button key={id} className={task===id?'task-option selected':'task-option'} onClick={()=>setTask(id)}><WandSparkles size={17}/><span>{t(key)}</span><CircleDot size={16}/></button>)}</div><div className="ai-safety"><ShieldCheck size={22}/><span>{t('safeAI')}</span></div></Panel><Panel className="ai-output"><div className="ai-output-header"><span><Terminal size={17}/> analyst_prompt.txt</span><div><button className="icon-btn" title={t('copyPrompt')} disabled={!prompt} onClick={copy}>{copied?<Check size={17}/>:<Copy size={17}/>}</button><button className="icon-btn" title={t('downloadPrompt')} disabled={!prompt} onClick={()=>downloadText('analyst_prompt.txt',prompt)}><Download size={17}/></button></div></div>{error?<div className="inline-error">{error}</div>:<pre>{busy?t('loading'):prompt}</pre>}<div className="ai-bottom"><Pill color="teal">{t('allSynthetic')}</Pill><button onClick={copy} className="btn btn-primary" disabled={!prompt}><Copy size={16}/>{copied?t('copySuccess'):t('copyPrompt')}</button></div></Panel></div></motion.div>
}

function App() {
  const [page,setPage] = useState('overview')
  const [lang,setLang] = useState(()=>localStorage.getItem('nbo_language')||'ka')
  const [theme,setTheme] = useState(()=>localStorage.getItem('nbo_theme')||'dark')
  const [mobileOpen,setMobileOpen] = useState(false)
  const t = key => messages[lang][key] || key
  useEffect(()=>{document.documentElement.dataset.theme=theme;localStorage.setItem('nbo_theme',theme)},[theme])
  useEffect(()=>{document.documentElement.lang=lang;localStorage.setItem('nbo_language',lang)},[lang])
  const navigate = id => {setPage(id);setMobileOpen(false);window.scrollTo({top:0,behavior:'smooth'})}
  return <div className="shell"><AnimatePresence>{mobileOpen&&<motion.div className="sidebar-scrim" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} onClick={()=>setMobileOpen(false)}/>}</AnimatePresence><aside className={`sidebar ${mobileOpen?'open':''}`}><div className="brand"><div className="brand-symbol"><Layers3 size={25}/></div><div><strong>nextbest<span>offer</span></strong><small>INTELLIGENCE STUDIO</small></div><button className="mobile-close" onClick={()=>setMobileOpen(false)}><X size={18}/></button></div><div className="nav-label">{t('workspace')}</div><nav className="nav">{NAV.map(([id,Icon])=><button key={id} onClick={()=>navigate(id)} className={`nav-item ${page===id?'active':''}`}><Icon size={19}/><span>{t(id)}</span>{page===id&&<span className="nav-active-mark"/>}</button>)}</nav><div className="sidebar-bottom"><div className="sidebar-status"><div className="status-icon"><Activity size={19}/></div><div><strong>{t('mlOperational')}</strong><small><i/>{t('liveModel')}</small></div></div><div className="sidebar-footer"><ShieldCheck size={15}/><span>{t('allSynthetic')}</span></div></div></aside>
    <div className="main-shell"><header className="topbar"><div className="topbar-left"><button className="icon-btn menu-trigger" onClick={()=>setMobileOpen(true)}><Menu size={21}/></button><div className="breadcrumb"><span>{t('workspace')}</span><ArrowRight size={13}/><strong>{t(page)}</strong></div></div><div className="topbar-right"><Pill color="teal"><span className="topbar-connected">{t('liveModel')}</span></Pill><div className="control-separator"/><button className="toolbar-switch" title={t('lang')} onClick={()=>setLang(lang==='en'?'ka':'en')}><Languages size={17}/><strong>{lang==='ka'?'ქარ':'ENG'}</strong></button><button className="toolbar-switch theme-switch" title={theme==='dark'?t('themeLight'):t('themeDark')} onClick={()=>setTheme(theme==='dark'?'light':'dark')}>{theme==='dark'?<Moon size={18}/>:<Sun size={18}/>}<span>{theme==='dark'?'Dark':'Light'}</span></button><div className="profile-dot">N</div></div></header><main className="page-content"><div className="top-caption"><span>{t('welcome')}</span><Pill color="violet">{t('allSynthetic')}</Pill></div><AnimatePresence mode="wait"><div key={page} className="page-switch">{page==='overview'?<Overview t={t} lang={lang} navigate={navigate}/>:page==='recommender'?<Recommender t={t} lang={lang}/>:page==='evaluation'?<Evaluation t={t} lang={lang}/>:page==='sql'?<SQLPage t={t} lang={lang}/>:page==='experiment'?<Experiment t={t} lang={lang}/>:<AIPage t={t} lang={lang}/>}</div></AnimatePresence><footer className="main-footer"><span>© 2026 NextBestOffer Lab</span><span><ShieldCheck size={14}/>{t('footer')}</span></footer></main></div>
  </div>
}

createRoot(document.getElementById('root')).render(<React.StrictMode><App/></React.StrictMode>)
