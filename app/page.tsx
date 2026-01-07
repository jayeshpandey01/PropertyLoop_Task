"use client"

import { useState, useEffect } from "react"
import { Sidebar } from "@/components/chatbot/sidebar"
import { ChatArea } from "@/components/chatbot/chat-area"
import { useChat } from "@/hooks/use-chat"

export default function ChatbotPage() {
  const { 
    chats, 
    currentChatId, 
    isLoading,
    createChat, 
    deleteChat, 
    selectChat, 
    addMessage, 
    sendMessage,
    checkHealth,
    updateChatContext 
  } = useChat()
  const [mounted, setMounted] = useState(false)
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking')

  useEffect(() => {
    setMounted(true)
    
    // Check backend health on mount
    const checkBackendHealth = async () => {
      const isHealthy = await checkHealth()
      setBackendStatus(isHealthy ? 'online' : 'offline')
    }
    
    checkBackendHealth()
  }, [checkHealth])

  if (!mounted) return null

  return (
    <div className="flex h-screen bg-[#0a0a0a] text-white overflow-hidden">
      {/* Backend Status Indicator */}
      <div className="absolute top-4 right-4 z-50">
        <div className={`flex items-center gap-2 px-3 py-1 rounded-full text-xs ${
          backendStatus === 'online' 
            ? 'bg-green-900/50 text-green-400 border border-green-500/30' 
            : backendStatus === 'offline'
            ? 'bg-red-900/50 text-red-400 border border-red-500/30'
            : 'bg-yellow-900/50 text-yellow-400 border border-yellow-500/30'
        }`}>
          <div className={`w-2 h-2 rounded-full ${
            backendStatus === 'online' 
              ? 'bg-green-400' 
              : backendStatus === 'offline'
              ? 'bg-red-400'
              : 'bg-yellow-400 animate-pulse'
          }`} />
          Backend {backendStatus === 'checking' ? 'Checking...' : backendStatus}
        </div>
      </div>

      <Sidebar
        chats={chats}
        currentChatId={currentChatId}
        onNewChat={createChat}
        onSelectChat={selectChat}
        onDeleteChat={deleteChat}
      />
      <ChatArea
        currentChatId={currentChatId}
        chats={chats}
        isLoading={isLoading}
        onAddMessage={addMessage}
        onSendMessage={sendMessage}
        onUpdateContext={updateChatContext}
      />
    </div>
  )
}
