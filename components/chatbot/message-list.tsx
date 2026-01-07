"use client"

import { useEffect, useRef } from "react"
import { FileText, Database } from "lucide-react"
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { Message } from "@/types/chat"

interface MessageListProps {
  messages: Message[]
}

export function MessageList({ messages }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-4">
      {messages.map((message) => (
        <div key={message.id} className={`flex ${message.isUser ? "justify-end" : "justify-start"}`}>
          <div className="max-w-xs lg:max-w-4xl">
            <div
              className={`px-4 py-3 rounded-lg ${
                message.isUser ? "bg-gradient-to-r from-blue-500 to-purple-600 text-white" : "bg-[#1a1a1a] text-gray-100"
              }`}
            >
              {message.isUser ? (
                <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              ) : (
                <div className="text-sm prose prose-invert prose-sm max-w-none">
                  <ReactMarkdown 
                    remarkPlugins={[remarkGfm]}
                    components={{
                      table: ({ children }) => (
                        <div className="overflow-x-auto my-4">
                          <table className="min-w-full border-collapse border border-gray-600 text-xs">
                            {children}
                          </table>
                        </div>
                      ),
                      thead: ({ children }) => (
                        <thead className="bg-gray-800">
                          {children}
                        </thead>
                      ),
                      th: ({ children }) => (
                        <th className="border border-gray-600 px-3 py-2 text-left font-semibold text-gray-200">
                          {children}
                        </th>
                      ),
                      td: ({ children }) => {
                        // Add color coding for performance indicators
                        const content = String(children);
                        let className = "border border-gray-600 px-3 py-2 text-xs";
                        
                        if (content.includes("🟢") || content.includes("Outperforming")) {
                          className += " text-green-400";
                        } else if (content.includes("🔴") || content.includes("Underperforming")) {
                          className += " text-red-400";
                        } else if (content.includes("🟡") || content.includes("Neutral")) {
                          className += " text-yellow-400";
                        } else if (content.includes("-$") || (content.includes("-") && content.includes("%"))) {
                          className += " text-red-300";
                        } else if (content.includes("$") && !content.includes("-")) {
                          className += " text-green-300";
                        } else {
                          className += " text-gray-300";
                        }
                        
                        return (
                          <td className={className}>
                            {children}
                          </td>
                        );
                      },
                      tr: ({ children }) => (
                        <tr className="hover:bg-gray-800/50">
                          {children}
                        </tr>
                      ),
                      h2: ({ children }) => (
                        <h2 className="text-lg font-semibold text-white mb-3 mt-4">
                          {children}
                        </h2>
                      ),
                      h3: ({ children }) => (
                        <h3 className="text-base font-semibold text-gray-200 mb-2 mt-3">
                          {children}
                        </h3>
                      ),
                      p: ({ children }) => (
                        <p className="text-gray-300 mb-2 leading-relaxed">
                          {children}
                        </p>
                      ),
                      strong: ({ children }) => (
                        <strong className="text-white font-semibold">
                          {children}
                        </strong>
                      ),
                      ul: ({ children }) => (
                        <ul className="list-disc list-inside text-gray-300 mb-2 space-y-1">
                          {children}
                        </ul>
                      ),
                      li: ({ children }) => (
                        <li className="text-gray-300">
                          {children}
                        </li>
                      ),
                      em: ({ children }) => (
                        <em className="text-gray-400 text-xs">
                          {children}
                        </em>
                      )
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              )}
            </div>
            
            {/* Sources - only show for assistant messages */}
            {!message.isUser && message.sources && message.sources.length > 0 && (
              <div className="mt-2 space-y-1">
                <p className="text-xs text-gray-500 px-2">Sources:</p>
                <div className="flex flex-wrap gap-2">
                  {message.sources.map((source, idx) => (
                    <div
                      key={idx}
                      className="flex items-center gap-1 bg-[#0f0f0f] border border-[#333] rounded-full px-3 py-1 text-xs text-gray-400"
                    >
                      {source.file === 'holdings.csv' ? (
                        <Database size={12} className="text-green-400" />
                      ) : (
                        <FileText size={12} className="text-blue-400" />
                      )}
                      <span>{source.file}</span>
                      <span className="text-gray-600">#{source.row_index}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
