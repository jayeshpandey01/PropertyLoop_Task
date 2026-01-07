"use client"

import { useState, useEffect } from "react"
import type { Chat, Message, ChatRequest, ChatResponse } from "@/types/chat"

const STORAGE_KEY = "resumate-chats"
const API_BASE_URL = "http://localhost:8000"

export function useChat() {
  const [chats, setChats] = useState<Chat[]>([])
  const [currentChatId, setCurrentChatId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      try {
        const parsedChats = JSON.parse(saved)
        setChats(parsedChats)
        if (parsedChats.length > 0) {
          setCurrentChatId(parsedChats[0].id)
        }
      } catch (error) {
        console.error("[v0] Failed to load chats:", error)
      }
    }
  }, [])

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(chats))
  }, [chats])

  const createChat = () => {
    const newChat: Chat = {
      id: Date.now().toString(),
      messages: [],
      context: "",
      createdAt: new Date().toISOString(),
    }
    setChats((prev) => [newChat, ...prev])
    setCurrentChatId(newChat.id)
  }

  const deleteChat = (chatId: string) => {
    setChats((prev) => prev.filter((chat) => chat.id !== chatId))
    if (currentChatId === chatId) {
      const remainingChat = chats.find((c) => c.id !== chatId)
      setCurrentChatId(remainingChat?.id || null)
    }
  }

  const selectChat = (chatId: string) => {
    setCurrentChatId(chatId)
  }

  const addMessage = (chatId: string, content: string, isUser: boolean, sources?: any[]) => {
    setChats((prev) =>
      prev.map((chat) => {
        if (chat.id === chatId) {
          const newMessage: Message = {
            id: Date.now().toString(),
            content,
            isUser,
            timestamp: new Date().toISOString(),
            sources,
          }
          return {
            ...chat,
            messages: [...chat.messages, newMessage],
          }
        }
        return chat
      }),
    )
  }

  const sendMessage = async (chatId: string, message: string, topK: number = 5) => {
    if (!message.trim()) return

    setIsLoading(true)
    
    // Add user message immediately
    addMessage(chatId, message, true)

    try {
      // Get current chat to use session ID
      const currentChat = chats.find(c => c.id === chatId)
      
      const request: ChatRequest = {
        session_id: currentChat?.sessionId,
        message: message.trim(),
        top_k: topK
      }

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data: ChatResponse = await response.json()

      // Update chat with session ID if it's new
      if (data.session_id && !currentChat?.sessionId) {
        setChats((prev) =>
          prev.map((chat) => {
            if (chat.id === chatId) {
              return { ...chat, sessionId: data.session_id }
            }
            return chat
          })
        )
      }

      // Add assistant response with sources
      addMessage(chatId, data.answer, false, data.sources)

    } catch (error) {
      console.error('Failed to send message:', error)
      addMessage(chatId, 'Sorry, I encountered an error while processing your message. Please make sure the backend server is running.', false)
    } finally {
      setIsLoading(false)
    }
  }

  const checkHealth = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`)
      return response.ok
    } catch (error) {
      console.error('Health check failed:', error)
      return false
    }
  }

  const updateChatContext = (chatId: string, context: string) => {
    setChats((prev) =>
      prev.map((chat) => {
        if (chat.id === chatId) {
          return {
            ...chat,
            context,
          }
        }
        return chat
      }),
    )
  }

  return {
    chats,
    currentChatId,
    isLoading,
    createChat,
    deleteChat,
    selectChat,
    addMessage,
    sendMessage,
    checkHealth,
    updateChatContext,
  }
}
