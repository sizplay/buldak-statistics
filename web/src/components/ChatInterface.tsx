"use client";

import { useState, useEffect, useRef } from "react";
import apiClient, { ChatMessage } from "@/lib/api";
import ChartMessage from "./ChartMessage";

interface Message {
  role: "user" | "assistant";
  content: string;
  isLoading?: boolean;
  chartData?: any;
  sqlQuery?: string;  // SQL 쿼리
  thinking?: string;  // 사고 과정
}

interface ChatInterfaceProps {
  initialQuestion?: string;
}

export default function ChatInterface({ initialQuestion }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (initialQuestion && initialQuestion !== input) {
      setInput(initialQuestion);
      // 자동으로 질문 실행
      submitQuestion(initialQuestion);
    }
  }, [initialQuestion]);

  const submitQuestion = async (question: string) => {
    if (!question.trim() || isLoading) return;

    const userMessage: Message = { role: "user", content: question };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    // 로딩 메시지 추가
    setMessages((prev) => [
      ...prev,
      { role: "assistant", content: "생각 중...", isLoading: true },
    ]);

    try {
      // 이전 대화 히스토리 구성 (로딩 메시지 제외)
      const conversationHistory: ChatMessage[] = messages
        .filter((msg) => !msg.isLoading)
        .map((msg) => ({
          role: msg.role,
          content: msg.content,
        }));

      // 현재 질문도 히스토리에 추가
      conversationHistory.push({ role: "user", content: question });

      const response = await apiClient.query(question, conversationHistory);

      // 로딩 메시지 제거하고 실제 응답 추가
      setMessages((prev) => {
        const filtered = prev.filter((msg) => !msg.isLoading);
        return [
          ...filtered,
          {
            role: "assistant",
            content: response.success
              ? response.answer || "결과가 없습니다."
              : `오류: ${response.error}`,
            chartData: response.chartData,
            sqlQuery: response.sql_query,
            thinking: response.thinking,
          },
        ];
      });
    } catch (error: any) {
      setMessages((prev) => {
        const filtered = prev.filter((msg) => !msg.isLoading);
        return [
          ...filtered,
          {
            role: "assistant",
            content: `오류가 발생했습니다: ${error.message}`,
          },
        ];
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await submitQuestion(input);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg h-[calc(100vh-100px)] flex flex-col">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 dark:text-gray-400 mt-20">
            <p className="text-lg">👋 안녕하세요!</p>
            <p className="mt-2">
              TikTok 불닭 콘텐츠에 대해 궁금한 것을 물어보세요.
            </p>
          </div>
        ) : (
          messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${
                message.role === "user" ? "justify-end" : "justify-start"
              }`}
            >
              <div
                className={`max-w-[80%] rounded-lg px-4 py-2 ${
                  message.role === "user"
                    ? "bg-red-500 text-white"
                    : message.isLoading
                    ? "bg-gray-200 text-gray-700 italic"
                    : "bg-gray-200 text-gray-900"
                }`}
              >
                {message.role === "assistant" && !message.isLoading ? (
                  <>
                    {/* Thinking 과정 표시 */}
                    {message.thinking && (
                      <div className="mb-3 p-2 bg-blue-50 border-l-4 border-blue-400 rounded text-sm text-blue-800">
                        <div className="text-blue-600 text-[10px] font-semibold mb-1">💭 Thinking:</div>
                        <p className="italic">{message.thinking}</p>
                      </div>
                    )}
                    {/* SQL 쿼리 표시 */}
                    {message.sqlQuery && (
                      <div className="mb-3 p-2 bg-gray-800 rounded text-xs font-mono text-green-400 overflow-x-auto">
                        <div className="text-gray-400 text-[10px] mb-1">🔍 SQL Query:</div>
                        <code>{message.sqlQuery}</code>
                      </div>
                    )}
                    {/* 답변 표시 */}
                    <div
                      className="whitespace-pre-wrap"
                      dangerouslySetInnerHTML={{
                        __html: message.content
                          .replace(/\*\*(.+?)\*\*/g, '<strong class="font-bold text-red-600">$1</strong>')
                          .replace(/\n/g, '<br />')
                      }}
                    />
                  </>
                ) : (
                  <p className="whitespace-pre-wrap">{message.content}</p>
                )}
                {message.chartData && <ChartMessage chartData={message.chartData} />}
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="border-t p-4">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="질문을 입력하세요..."
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 dark:bg-gray-700 dark:text-white dark:border-gray-600"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className="px-6 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 disabled:bg-gray-400 disabled:cursor-not-allowed transition"
          >
            {isLoading ? "..." : "전송"}
          </button>
        </div>
      </form>
    </div>
  );
}
