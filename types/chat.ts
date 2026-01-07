export interface Message {
  id: string
  content: string
  isUser: boolean
  timestamp: string
  sources?: Source[]
}

export interface Source {
  file: string
  row_index: number
}

export interface Chat {
  id: string
  messages: Message[]
  context: string
  createdAt: string
  sessionId?: string
}

export interface ChatRequest {
  session_id?: string
  message: string
  top_k?: number
}

export interface ChatResponse {
  session_id: string
  answer: string
  sources: Source[]
}
