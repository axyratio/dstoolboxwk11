import { useState, useCallback, useRef } from 'react'
import { sendMessage } from '../services/chatService'

export function useChat() {
  const [messages, setMessages] = useState([])
  const [loading,  setLoading]  = useState(false)
  const [error,    setError]    = useState(null)
  const convRef = useRef(null)

  const send = useCallback(async (text) => {
    if (!text.trim()) return
    setMessages(prev => [...prev, { role: 'user', text }])
    setLoading(true); setError(null)
    try {
      const result = await sendMessage({ prompt: text, conversation_id: convRef.current })
      convRef.current = result.conversation_id
      setMessages(prev => [...prev, {
        role: 'assistant', text: result.answer, sources: result.sources
      }])
    } catch(e) {
      const msg = e?.response?.data?.error || e.message || 'ส่งข้อความไม่สำเร็จ'
      setError(msg)
      setMessages(prev => [...prev, { role: 'error', text: msg }])
    } finally { setLoading(false) }
  }, [])

  const reset = useCallback(() => {
    setMessages([]); setError(null); convRef.current = null
  }, [])

  return { messages, loading, error, send, reset }
}
