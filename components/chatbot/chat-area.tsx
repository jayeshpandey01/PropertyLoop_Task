"use client"

import type React from "react"

import { useState, useRef } from "react"
import { Plus, Mic, Zap, Paperclip, X, TrendingUp } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { MessageList } from "./message-list"
import { QuickActions } from "./quick-actions"
import type { Chat } from "@/types/chat"

interface ChatAreaProps {
  currentChatId: string | null
  chats: Chat[]
  isLoading: boolean
  onAddMessage: (chatId: string, content: string, isUser: boolean) => void
  onSendMessage: (chatId: string, message: string, topK?: number) => Promise<void>
  onUpdateContext: (chatId: string, context: string) => void
}

export function ChatArea({ currentChatId, chats, isLoading: globalLoading, onAddMessage, onSendMessage, onUpdateContext }: ChatAreaProps) {
  const [input, setInput] = useState("")
  const [topK, setTopK] = useState(5)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const currentChat = chats.find((c) => c.id === currentChatId)

  const hasMessages = (currentChat?.messages.length ?? 0) > 0
  const isLoading = globalLoading

  const handleSend = async () => {
    if (!input.trim() || !currentChatId || isLoading) return

    await onSendMessage(currentChatId, input, topK)
    setInput("")
  }

  if (!currentChatId) {
    return (
      <div className="flex-1 flex items-center justify-center bg-[#0a0a0a]">
        <div className="text-center">
          <p className="text-gray-400">Create a new chat to get started</p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col bg-[#0a0a0a] overflow-hidden">
      {/* {hasMessages && (
        <div className="p-8 border-b border-white/10 bg-gradient-to-r from-blue-900/20 to-purple-900/20 backdrop-blur-sm">
          <div className="flex flex-col items-center animate-fade-in">
            <div className="mb-6 w-24 h-24 rounded-2xl bg-gradient-to-br from-blue-400 via-purple-500 to-pink-400 p-1 animate-pulse-glow">
              <div className="w-full h-full rounded-2xl bg-gradient-main flex items-center justify-center">
                <TrendingUp className="text-white" size={32} />
              </div>
            </div>
            <h2 className="text-4xl font-light text-gradient mb-3 text-glow">Portfolio Assistant</h2>
            <p className="text-gray-400 text-lg text-center max-w-md">
              Your AI-powered portfolio analytics companion
            </p>
          </div>
        </div>
      )} */}

      {/* Messages */}
      <MessageList messages={currentChat?.messages || []} />

      {/* Quick Actions - only show when no messages */}
      {/* {!hasMessages && <QuickActions />} */}

      {/* Welcome Area */}
      {!hasMessages && (
        <div className="flex-1 flex items-center justify-center px-8 py-12">
          <div className="w-full max-w-4xl animate-fade-in">
            <div className="space-y-8">
              {/* Enhanced Welcome Message */}
              <div className="text-center mb-12">
                <div className="mb-8 w-32 h-32 rounded-3xl bg-gradient-to-br from-blue-400 via-purple-500 to-pink-400 p-1 mx-auto animate-pulse-glow">
                  <div className="w-full h-full rounded-3xl bg-gradient-main flex items-center justify-center">
                    <TrendingUp className="text-white" size={48} />
                  </div>
                </div>
                <h3 className="text-4xl font-light text-gradient mb-6 text-glow">Welcome to Portfolio Analytics</h3>
                <p className="text-gray-400 text-lg max-w-2xl mx-auto leading-relaxed">
                  Ask questions about your portfolio data and get beautifully formatted insights with professional analysis. 
                  I can analyze your holdings, trades, and calculate comprehensive metrics.
                </p>
              </div>

              {/* Enhanced Sample Questions */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                <button
                  onClick={() => setInput("Which funds performed better based on yearly profit and loss?")}
                  className="sample-card text-left"
                >
                  <div className="sample-card-icon">🏆</div>
                  <p className="sample-card-title">Fund Performance</p>
                  <p className="sample-card-desc">Comprehensive fund ranking by YTD P&L with metrics</p>
                </button>
                <button
                  onClick={() => setInput("What is my total PnL?")}
                  className="sample-card text-left"
                >
                  <div className="sample-card-icon">💰</div>
                  <p className="sample-card-title">Total PnL</p>
                  <p className="sample-card-desc">See PnL breakdown by period (DTD, QTD, MTD, YTD)</p>
                </button>
                <button
                  onClick={() => setInput("Show me top performing funds")}
                  className="sample-card text-left"
                >
                  <div className="sample-card-icon">📈</div>
                  <p className="sample-card-title">Best Performers</p>
                  <p className="sample-card-desc">Top profitable funds with return percentages</p>
                </button>
                <button
                  onClick={() => setInput("What are my top holdings by value?")}
                  className="sample-card text-left"
                >
                  <div className="sample-card-icon">📊</div>
                  <p className="sample-card-title">Top Holdings</p>
                  <p className="sample-card-desc">View top holdings by market value with fund allocation</p>
                </button>
              </div>

              {/* Enhanced Chat Input for Initial Message */}
              <div className="flex gap-4 max-w-3xl mx-auto">
                <div className="flex-1 glass-card rounded-2xl p-2">
                  <div className="flex items-center gap-3 px-4 py-3">
                    <Input
                      placeholder="Ask a question about your portfolio..."
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      onKeyPress={(e) => e.key === "Enter" && !isLoading && handleSend()}
                      className="flex-1 bg-transparent border-0 text-white placeholder:text-gray-400 focus-visible:ring-0 text-base"
                    />
                  </div>
                </div>
                <Button
                  onClick={handleSend}
                  disabled={!input.trim() || isLoading}
                  className="btn-primary px-8 py-4 text-base h-auto"
                >
                  {isLoading ? (
                    <div className="loading-dots">
                      <div className="loading-dot" style={{"--delay": "0s"} as any}></div>
                      <div className="loading-dot" style={{"--delay": "0.2s"} as any}></div>
                      <div className="loading-dot" style={{"--delay": "0.4s"} as any}></div>
                    </div>
                  ) : (
                    <>
                      <Zap size={20} />
                      Ask
                    </>
                  )}
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Input Area - shown after first message */}
      {hasMessages && (
        <div className="p-6 border-t border-[#333] bg-[#0a0a0a]">
          <div className="flex gap-3 items-end">
            <div className="flex-1">
              <div className="flex items-center gap-2 bg-[#1a1a1a] rounded-full px-4 py-3 border border-[#333]">
                <Button variant="ghost" size="sm" className="w-6 h-6 p-0 text-gray-400 hover:text-white">
                  <Plus size={20} />
                </Button>
                <Input
                  placeholder="Ask another question..."
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={(e) => e.key === "Enter" && !isLoading && handleSend()}
                  className="flex-1 bg-transparent border-0 text-white placeholder:text-gray-500 focus-visible:ring-0"
                />
                <Button variant="ghost" size="sm" className="w-6 h-6 p-0 text-gray-400 hover:text-white">
                  <Mic size={20} />
                </Button>
              </div>
              <div className="flex items-center gap-2 mt-2 px-4">
                <span className="text-xs text-gray-500">Results:</span>
                <select
                  value={topK}
                  onChange={(e) => setTopK(Number(e.target.value))}
                  className="bg-[#1a1a1a] border border-[#333] rounded px-2 py-1 text-xs text-gray-300"
                >
                  <option value={3}>3</option>
                  <option value={5}>5</option>
                  <option value={10}>10</option>
                </select>
              </div>
            </div>
            <Button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white rounded-full px-6 font-semibold gap-2 disabled:opacity-50"
            >
              <Zap size={18} />
              {isLoading ? "..." : "Ask"}
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
