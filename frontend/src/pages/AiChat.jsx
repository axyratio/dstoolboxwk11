import { useState, useRef, useEffect } from 'react'

const API = '/api/chat/'

function Bubble({ msg }) {
  const isUser = msg.role === 'user'
  return (
    <div className={`flex gap-3 mb-4 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center
        text-xs font-bold shrink-0 ${isUser ? 'bg-cyan-500 text-slate-900' : 'bg-indigo-600 text-white'}`}>
        {isUser ? 'U' : 'AI'}
      </div>
      <div className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap
        ${isUser
          ? 'bg-cyan-500 text-slate-900 rounded-tr-sm'
          : 'bg-slate-800 text-slate-100 border border-slate-700/60 rounded-tl-sm'}`}>
        {msg.content}
      </div>
    </div>
  )
}

function Typing() {
  return (
    <div className="flex gap-3 mb-4">
      <div className="w-8 h-8 rounded-full bg-indigo-600 flex items-center
        justify-center text-xs text-white font-bold shrink-0">AI</div>
      <div className="bg-slate-800 border border-slate-700/60 rounded-2xl
        rounded-tl-sm px-4 py-3 flex gap-1.5 items-center">
        {[0,1,2].map(i => (
          <span key={i} className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce"
            style={{animationDelay:`${i*0.15}s`}} />
        ))}
      </div>
    </div>
  )
}

export default function AiChat() {
  const [messages, setMessages] = useState([])
  const [input,    setInput]    = useState('')
  const [loading,  setLoading]  = useState(false)
  const [error,    setError]    = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function send() {
    const text = input.trim()
    if (!text || loading) return
    setInput('')
    setError('')

    const userMsg = { role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)

    // ส่ง history ทั้งหมดไปด้วย (ยกเว้น system message)
    const history = [...messages, userMsg]

    try {
      const res = await fetch(API, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ message: text, history }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`)
      setMessages(prev => [...prev, { role: 'assistant', content: data.reply }])
    } catch(e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function onKey(e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: '#020617',
      display: 'flex',
      flexDirection: 'column',
    }}>
      {/* Header */}
      <div style={{
        borderBottom: '1px solid #1e293b',
        background: '#0f172a',
        padding: '16px 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}>
        <div style={{ display:'flex', alignItems:'center', gap:10 }}>
          <span style={{
            width:10, height:10, borderRadius:'50%',
            background:'#22d3ee', display:'inline-block',
            animation:'pulse 2s infinite'
          }} />
          <span style={{ color:'white', fontWeight:'bold', letterSpacing:2, fontSize:14 }}>
            🏃 RALLY AI CHAT
          </span>
        </div>
        <button onClick={() => { setMessages([]); setError('') }}
          style={{
            fontSize:12, color:'#64748b', border:'1px solid #334155',
            borderRadius:8, padding:'6px 12px', background:'none', cursor:'pointer'
          }}>
          ↺ ล้างแชท
        </button>
      </div>

      {/* Messages */}
      <div style={{ flex:1, overflowY:'auto', padding:'24px 16px' }}>
        {messages.length === 0 && (
          <div style={{ textAlign:'center', paddingTop:80, color:'#475569' }}>
            <div style={{ fontSize:48, marginBottom:12 }}>🏃</div>
            <p style={{ color:'#94a3b8', marginBottom:8 }}>Rally AI พร้อมตอบทุกคำถาม</p>
            <p style={{ fontSize:13 }}>พิมพ์ข้อความแล้วกด Enter</p>
          </div>
        )}
        <div style={{ maxWidth:720, margin:'0 auto' }}>
          {messages.map((m,i) => <Bubble key={i} msg={m} />)}
          {loading && <Typing />}
          {error && (
            <div style={{
              color:'#f87171', fontSize:13, background:'rgba(239,68,68,0.1)',
              border:'1px solid rgba(239,68,68,0.3)', borderRadius:8,
              padding:'8px 12px', marginBottom:12
            }}>
              ❌ {error}
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* Input */}
      <div style={{
        borderTop: '1px solid #1e293b',
        background: '#0f172a',
        padding: '16px',
      }}>
        <div style={{ maxWidth:720, margin:'0 auto', display:'flex', gap:12 }}>
          <textarea
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={onKey}
            rows={1}
            placeholder="พิมพ์คำถาม... (Enter ส่ง, Shift+Enter ขึ้นบรรทัดใหม่)"
            style={{
              flex:1, background:'#1e293b', border:'1px solid #334155',
              borderRadius:12, padding:'12px 16px', color:'white',
              fontSize:14, resize:'none', outline:'none',
              fontFamily:'inherit', minHeight:46,
            }}
          />
          <button onClick={send} disabled={loading || !input.trim()}
            style={{
              width:48, height:48, borderRadius:12,
              background: loading || !input.trim() ? '#164e63' : '#06b6d4',
              color: '#0f172a', fontWeight:'bold', fontSize:20,
              border:'none', cursor: loading || !input.trim() ? 'not-allowed' : 'pointer',
              alignSelf:'flex-end', flexShrink:0,
            }}>
            ↑
          </button>
        </div>
      </div>

      <style>{`
        @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
        @keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-6px)} }
        .animate-bounce { animation: bounce 0.8s ease-in-out infinite; }
      `}</style>
    </div>
  )
}
