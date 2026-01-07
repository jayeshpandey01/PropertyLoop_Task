"use client"

import { Trash2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import type { Chat } from "@/types/chat"

interface ChatItemProps {
  chat: Chat
  isActive: boolean
  onSelect: () => void
  onDelete: () => void
}

export function ChatItem({ chat, isActive, onSelect, onDelete }: ChatItemProps) {
  const title = chat.messages[0]?.content.substring(0, 30) || "New Chat"

  return (
    <div
      onClick={onSelect}
      className={`p-3 rounded-lg cursor-pointer group transition-colors ${
        isActive ? "bg-[#2a2a2a]" : "hover:bg-[#2a2a2a]"
      }`}
    >
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-300 truncate flex-1">{title}</p>
        <Button
          variant="ghost"
          size="sm"
          className="opacity-0 group-hover:opacity-100 transition-opacity w-6 h-6 p-0 text-gray-400 hover:text-red-400"
          onClick={(e) => {
            e.stopPropagation()
            onDelete()
          }}
        >
          <Trash2 size={16} />
        </Button>
      </div>
    </div>
  )
}
