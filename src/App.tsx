import { useState } from "react";
import {
  Activity, ArrowDownRight, ArrowRight, Atom, Award, BookOpen,
  BrainCircuit, CalendarDays, Check, ChevronDown, CircleHelp,
  Clock3, Compass, Flame, GraduationCap, LayoutDashboard, Library,
  Menu, MessageCircle, MoreHorizontal, Search, Settings2, Sparkles,
  Target, Trophy, X, Zap
} from "lucide-react";

type Page = "Dashboard" | "Discover" | "My Learning" | "AI Tutor" | "Exam Centre" | "Achievements" | "My Progress";

const navigation: { label: Page; icon: typeof LayoutDashboard }[] = [
  { label: "Dashboard", icon: LayoutDashboard },
  { label: "Discover", icon: Compass },
  { label: "My Learning", icon: Library },
  { label: "AI Tutor", icon: BrainCircuit },
  { label: "Exam Centre", icon: GraduationCap },
];

const assessments = [
  { name: "JMSS", detail: "John Monash Science School", category: "School entrance" },
  { name: "NAPLAN", detail: "Literacy and numeracy", category: "National assessment" },
  { name: "Selective school exams", detail: "Selective entry preparation", category: "School entrance" },
  { name: "Academic scholarships", detail: "Scholarship preparation", category: "Scholarships" },
  { name: "ICAS", detail: "International Competitions and Assessments", category: "Academic competition" },
  { name: "VHAP", detail: "Victorian High-Ability Program", category: "Extension learning" },
  { name: "University entrance", detail: "Preparation and foundational skills", category: "University" },
  { name: "Other entrance examinations", detail: "Build a practice plan", category: "Other" },
];

function App() {
  const [page, setPage] = useState<Page>("Dashboard");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [selectedAssessment, setSelectedAssessment] = useState("JMSS");
  const [format, setFormat] = useState("Individual practice");
  const [difficulty, setDifficulty] = useState("Intermediate");
  const [topic, setTopic] = useState("Mathematical reasoning");
  const [sessionStarted, setSessionStarted] = useState(false);
  const [search, setSearch] = useState("");

  const goTo = (next: Page) => {
    setPage(next);
    setMobileOpen(false);
    setSessionStarted(false);
  };

  const pageTitle = page === "Dashboard" ? "Your learning space" : page;

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><span>N</span></div>
          <div><div className="brand-name">NOVA</div><div className="brand-tag">LEARN WITHOUT LIMITS</div></div>
          <button className="mobile-close icon-button" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={18}/></button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {navigation.map(({ label, icon: Icon }) => (
            <button key={label} className={`nav-item ${page === label ? "active" : ""}`} onClick={() => goTo(label)}>
              <Icon size={18}/><span>{label}</span>{label === "AI Tutor" && <span className="nav-new">NEW</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-divider"/>
        <div className="workspace-label">YOUR SPACE</div>
        <nav className="nav-list">
          {([{ label: "Achievements" as Page, icon: Trophy }, { label: "My Progress" as Page, icon: Activity }] as const).map(({label, icon: Icon}) => (
            <button key={label} className={`nav-item ${page === label ? "active" : ""}`} onClick={() => goTo(label)}><Icon size={18}/><span>{label}</span></button>
          ))}
        </nav>
        <div className="sidebar-spacer"/>
        <div className="sidebar-promo">
          <div className="promo-icon"><Sparkles size={17}/></div>
          <div className="promo-title">Curiosity looks good on you.</div>
          <p>Small steps today. Big possibilities tomorrow.</p>
        </div>
        <button className="profile-row" onClick={() => goTo("My Progress")}>
          <div className="avatar">N</div><div className="profile-copy"><strong>NOVA learner</strong><span>Your learning profile</span></div><MoreHorizontal size={18} className="muted"/>
        </button>
      </aside>

      {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close navigation"/>}

      <main className="main-area">
        <header className="topbar">
          <button className="mobile-menu icon-button" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={20}/></button>
          <div className="breadcrumb"><span>Workspace</span><span className="crumb-slash">/</span><strong>{page}</strong></div>
          <div className="topbar-actions">
            <label className="search-box"><Search size={16}/><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search NOVA..." /></label>
            <button className="icon-button help-button" aria-label="Help"><CircleHelp size={19}/></button>
            <div className="top-avatar">N</div>
          </div>
        </header>

        <div className="page-content">
          {page === "Dashboard" && <Dashboard onNavigate={goTo}/>}
          {page === "Exam Centre" && <ExamCentre
            assessment={selectedAssessment} setAssessment={setSelectedAssessment}
            format={format} setFormat={setFormat} difficulty={difficulty} setDifficulty={setDifficulty}
            topic={topic} setTopic={setTopic} started={sessionStarted} setStarted={setSessionStarted}
          />}
          {page === "Discover" && <SimplePage title="Find your next thing" subtitle="Explore topics, courses and ideas worth getting curious about." icon={<Compass/>} items={["Science & discovery", "Mathematics", "Technology & coding", "Humanities", "Creative skills", "Languages"]}/>}
          {page === "My Learning" && <SimplePage title="Your learning library" subtitle="Your courses and learning activities will live here." icon={<BookOpen/>} items={["Continue learning", "Saved courses", "Recently viewed"]}/>}
          {page === "AI Tutor" && <TutorPage/>}
          {page === "Achievements" && <SimplePage title="Every step counts" subtitle="Your milestones, achievements and learning streaks." icon={<Trophy/>} items={["First steps", "Curiosity streak", "Knowledge explorer"]}/>}
          {page === "My Progress" && <SimplePage title="Your progress" subtitle="A clearer picture of the skills you're building." icon={<Activity/>} items={["Learning activity", "Skills overview", "Practice history"]}/>}
        </div>
      </main>
    </div>
  );
}

function Dashboard({onNavigate}: {onNavigate: (page: Page) => void}) {
  return <div className="content-wrap">
    <div className="welcome-row"><div><div className="eyebrow"><span className="eyebrow-dot"/> YOUR JOURNEY STARTS HERE</div><h1>Make today <span>count.</span></h1><p className="page-subtitle">A little progress every day adds up to something extraordinary.</p></div><div className="date-chip"><CalendarDays size={15}/> YOUR LEARNING DASHBOARD</div></div>
    <section className="hero-banner">
      <div className="hero-orb orb-one"/><div className="hero-orb orb-two"/>
      <div className="hero-copy"><div className="hero-kicker"><Sparkles size={14}/> A WORLD OF KNOWLEDGE, OPEN</div><h2>Stay curious.<br/><span>Go further.</span></h2><p>Discover new ideas, strengthen your skills and find out what you're capable of.</p><button className="primary-button" onClick={() => onNavigate("Discover")}>Explore learning <ArrowRight size={16}/></button></div>
      <div className="hero-art"><div className="orbit orbit-a"/><div className="orbit orbit-b"/><div className="planet"><div className="planet-core"/></div><div className="floating-symbol symbol-a"><Atom size={22}/></div><div className="floating-symbol symbol-b"><Zap size={20}/></div><div className="floating-symbol symbol-c"><BrainCircuit size={20}/></div></div>
      <div className="hero-index">01 <span>/ 04</span></div>
    </section>
    <div className="section-heading"><div><div className="eyebrow">YOUR OVERVIEW</div><h2>Learning at a glance</h2></div><button className="text-button" onClick={() => onNavigate("My Progress")}>View progress <ArrowRight size={15}/></button></div>
    <div className="stats-grid">
      <StatCard icon={<Flame/>} label="Learning streak" value="0 days" note="Your next chapter starts today" tone="orange"/>
      <StatCard icon={<Clock3/>} label="Time invested" value="0 hrs" note="Time spent learning" tone="blue"/>
      <StatCard icon={<Target/>} label="Activities done" value="0" note="Every attempt is progress" tone="violet"/>
      <StatCard icon={<Award/>} label="Achievements" value="0" note="Milestones waiting ahead" tone="green"/>
    </div>
    <div className="dashboard-columns">
      <section className="panel continue-panel"><div className="panel-heading"><div><div className="eyebrow">PICK UP WHERE YOU LEFT OFF</div><h3>Your learning path</h3></div><button className="icon-button" aria-label="More options"><MoreHorizontal size={19}/></button></div><div className="empty-learning"><div className="empty-icon"><BookOpen size={23}/></div><div><strong>Your next lesson is waiting.</strong><p>Choose a topic and start building your learning path.</p></div><button className="outline-button" onClick={() => onNavigate("Discover")}>Browse topics <ArrowRight size={15}/></button></div></section>
      <section className="panel exam-panel"><div className="panel-heading"><div><div className="eyebrow">PREPARE WITH PURPOSE</div><h3>Exam Centre</h3></div><div className="exam-mini-icon"><GraduationCap size={19}/></div></div><p className="panel-description">Build confidence with structured practice for assessments and entrance examinations.</p><div className="exam-tags"><span>JMSS</span><span>NAPLAN</span><span>ICAS</span><span>Scholarships</span></div><button className="outline-button full-button" onClick={() => onNavigate("Exam Centre")}>Explore Exam Centre <ArrowRight size={15}/></button></section>
    </div>
    <div className="bottom-note"><Sparkles size={15}/> NOVA is a place to learn at your own pace. There's no rush — just room to grow.</div>
  </div>;
}

function StatCard({icon,label,value,note,tone}: {icon: React.ReactNode;label:string;value:string;note:string;tone:string}) {
  return <div className="stat-card"><div className={`stat-icon ${tone}`}>{icon}</div><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></div>;
}

function ExamCentre({assessment,setAssessment,format,setFormat,difficulty,setDifficulty,topic,setTopic,started,setStarted}: {
  assessment:string;setAssessment:(v:string)=>void;format:string;setFormat:(v:string)=>void;difficulty:string;setDifficulty:(v:string)=>void;topic:string;setTopic:(v:string)=>void;started:boolean;setStarted:(v:boolean)=>void;
}) {
  return <div className="content-wrap">
    <div className="welcome-row"><div><div className="eyebrow"><span className="eyebrow-dot"/> PREPARE WITH PURPOSE</div><h1>NOVA <span>Exam Centre.</span></h1><p className="page-subtitle">Practice with intention. Understand your progress. Build confidence.</p></div><div className="date-chip"><GraduationCap size={16}/> AUSTRALIA FIRST</div></div>
    <div className="exam-intro"><div><div className="hero-kicker"><Target size={14}/> YOUR NEXT CHALLENGE</div><h2>Preparation starts<br/>with <span>one question.</span></h2><p>Choose an assessment and create a practice session that fits your goals.</p></div><div className="exam-intro-art"><div className="exam-ring ring-one"/><div className="exam-ring ring-two"/><div className="exam-cap"><GraduationCap size={52}/></div></div></div>
    <div className="exam-layout">
      <section className="panel setup-panel"><div className="panel-heading"><div><div className="eyebrow">SESSION BUILDER</div><h3>Build your practice</h3></div><span className="step-label">01 — 03</span></div>
        <label className="field-label">Choose an assessment</label>
        <div className="assessment-grid">{assessments.map((item) => <button key={item.name} className={`assessment-option ${assessment===item.name?"selected":""}`} onClick={() => {setAssessment(item.name);setStarted(false);}}><span className="assessment-check">{assessment===item.name?<Check size={13}/>:null}</span><span className="assessment-name">{item.name}</span><span className="assessment-detail">{item.detail}</span></button>)}</div>
        <div className="field-row"><div className="field-group"><label className="field-label">Practice format</label><select value={format} onChange={e=>{setFormat(e.target.value);setStarted(false);}}><option>Individual practice</option><option>Full timed mock exam</option></select></div><div className="field-group"><label className="field-label">Difficulty</label><select value={difficulty} onChange={e=>{setDifficulty(e.target.value);setStarted(false);}}><option>Beginner</option><option>Intermediate</option><option>Advanced</option></select></div></div>
        <div className="field-group topic-field"><label className="field-label">Practice focus</label><select value={topic} onChange={e=>setTopic(e.target.value)}><option>Mathematical reasoning</option><option>Scientific reasoning</option><option>Logical problem-solving</option><option>Reading and comprehension</option><option>Mixed skills</option></select></div>
        <button className="primary-button start-button" onClick={()=>setStarted(true)}>Create practice session <ArrowRight size={16}/></button>
        {started && <div className="session-confirm"><div className="confirm-icon"><Check size={17}/></div><div><strong>Your practice setup is ready.</strong><p>{assessment} · {format} · {difficulty} · {topic}</p><small>Next step: the NOVA question session will be generated from this setup. Practice questions are unofficial and are not endorsed by the assessment provider.</small></div></div>}
      </section>
      <aside className="exam-side"><div className="panel side-info"><div className="side-info-icon"><BrainCircuit size={21}/></div><h3>Think deeper.<br/><span>Learn smarter.</span></h3><p>Good preparation is about more than getting an answer right. It's about understanding why.</p><div className="side-feature"><Check size={15}/> Step-by-step explanations</div><div className="side-feature"><Check size={15}/> Original practice questions</div><div className="side-feature"><Check size={15}/> Progress insights as you learn</div></div><div className="notice-panel"><div className="notice-title"><CircleHelp size={16}/> A note on practice material</div><p>NOVA practice activities are original, unofficial learning resources. They are not official exam papers and do not imply endorsement by any school or assessment organisation.</p></div></aside>
    </div>
  </div>;
}

function SimplePage({title,subtitle,icon,items}: {title:string;subtitle:string;icon:React.ReactNode;items:string[]}) {
  return <div className="content-wrap"><div className="eyebrow"><span className="eyebrow-dot"/> NOVA WORKSPACE</div><h1>{title}<span>.</span></h1><p className="page-subtitle">{subtitle}</p><div className="simple-grid">{items.map((item,i)=><div className="panel simple-tile" key={item}><div className="simple-icon">{icon}</div><div className="simple-tile-title">{item}</div><p>{i===0?"A new space to explore and build your skills.":"This area is part of the NOVA development roadmap."}</p><span className="coming-soon">IN DEVELOPMENT</span></div>)}</div></div>;
}

function TutorPage() {
  const [message,setMessage] = useState("");
  const [messages,setMessages] = useState<string[]>([]);
  const send = () => { if (!message.trim()) return; setMessages(old=>[...old,message.trim()]); setMessage(""); };
  return <div className="content-wrap"><div className="eyebrow"><span className="eyebrow-dot"/> YOUR LEARNING COMPANION</div><h1>Meet your <span>AI Tutor.</span></h1><p className="page-subtitle">Ask questions, explore ideas and work through problems step by step.</p><section className="panel tutor-panel"><div className="tutor-head"><div className="tutor-avatar"><BrainCircuit/></div><div><strong>NOVA Tutor</strong><span>Learning assistant · Early preview</span></div><span className="online-dot"/></div><div className="tutor-messages"><div className="tutor-bubble"><Sparkles size={16}/><p>Hi! I'm the NOVA Tutor preview. What topic are you curious about? I can help you plan what to learn, but full AI-powered answers are not connected yet.</p></div>{messages.map((m,i)=><div className="user-bubble" key={i}>{m}</div>)}</div><div className="tutor-input"><input value={message} onChange={e=>setMessage(e.target.value)} onKeyDown={e=>e.key==="Enter"&&send()} placeholder="Ask a question or tell me what you're learning..."/><button className="primary-button" onClick={send} aria-label="Send message"><ArrowRight size={17}/></button></div><p className="tutor-disclaimer">This preview stores messages only in the current page session. No external AI service is connected.</p></section></div>;
}

export default App;