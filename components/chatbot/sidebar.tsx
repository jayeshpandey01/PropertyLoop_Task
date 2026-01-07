"use client"

import { Plus, Search, Library, Settings } from "lucide-react"
import { Button } from "@/components/ui/button"
import { ChatItem } from "./chat-item"
import type { Chat } from "@/types/chat"

interface SidebarProps {
  chats: Chat[]
  currentChatId: string | null
  onNewChat: () => void
  onSelectChat: (chatId: string) => void
  onDeleteChat: (chatId: string) => void
}

export function Sidebar({ chats, currentChatId, onNewChat, onSelectChat, onDeleteChat }: SidebarProps) {
  return (
    <div className="w-64 bg-[#1a1a1a] border-r border-[#333] flex flex-col h-screen">
      {/* Header */}
      <div className="p-6 border-b border-[#333]">
        <div className="flex items-center gap-2 mb-6">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-400 to-purple-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">R</span>
          </div>
          <span className="text-xl font-bold">ResuMATE</span>
        </div>
      </div>

      {/* Main Menu */}
      <div className="p-4 border-b border-[#333]">
        <h3 className="text-xs text-gray-400 uppercase tracking-wider mb-3 font-semibold">Main menu</h3>
        <div className="space-y-2">
          <Button
            onClick={onNewChat}
            variant="ghost"
            className="w-full justify-start gap-2 text-sm text-gray-300 hover:text-white hover:bg-[#2a2a2a]"
          >
            <Plus size={18} />
            New chat
          </Button>
          <Button
            variant="ghost"
            className="w-full justify-start gap-2 text-sm text-gray-300 hover:text-white hover:bg-[#2a2a2a]"
          >
            <Search size={18} />
            Search chats
          </Button>
          <Button
            variant="ghost"
            className="w-full justify-start gap-2 text-sm text-gray-300 hover:text-white hover:bg-[#2a2a2a]"
          >
            <Library size={18} />
            Library
          </Button>
        </div>
      </div>

      {/* Chats List */}
      <div className="flex-1 overflow-y-auto p-4">
        <h3 className="text-xs text-gray-400 uppercase tracking-wider mb-3 font-semibold">Chats</h3>
        <div className="space-y-2">
          {chats.length === 0 ? (
            <p className="text-sm text-gray-500 py-4">No chats yet</p>
          ) : (
            chats.map((chat) => (
              <ChatItem
                key={chat.id}
                chat={chat}
                isActive={chat.id === currentChatId}
                onSelect={() => onSelectChat(chat.id)}
                onDelete={() => onDeleteChat(chat.id)}
              />
            ))
          )}
        </div>
      </div>

      {/* Account Section */}
      <div className="border-t border-[#333] p-4">
        <h3 className="text-xs text-gray-400 uppercase tracking-wider mb-3 font-semibold">My Account</h3>
        <div className="flex items-center justify-between p-3 rounded-lg bg-[#2a2a2a]">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-400 to-purple-600 rounded-full" />
            <div className="text-sm">
              <p className="font-medium">Hi User</p>
              <p className="text-xs text-gray-400">Free Plan</p>
            </div>
          </div>
          <Settings size={16} className="text-gray-400" />
        </div>
      </div>
    </div>
  )
}
