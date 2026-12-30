"use client";

import { useEffect, useRef } from "react";
import type { ChatMessage } from "@/types";
import ChatInput from "./ChatInput";
import MessageBubble from "./MessageBubble";
import WelcomeScreen from "./WelcomeScreen";

interface ChatWindowProps {
  messages: ChatMessage[];
  onSend: (message: string) => void;
  isLoading?: boolean;
  error?: string | null;
  onUploadClick?: () => void;
}

export default function ChatWindow({
  messages,
  onSend,
  isLoading = false,
  error = null,
  onUploadClick,
}: ChatWindowProps) {
  const messageListRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const messageList = messageListRef.current;
    if (messageList) {
      messageList.scrollTop = messageList.scrollHeight;
    }
  }, [messages, isLoading]);

  return (
    <section className="chat-window" aria-label="Chat">
      <div
        ref={messageListRef}
        className="chat-message-list"
        role="log"
        aria-live="polite"
      >
        {messages.length === 0 ? (
          <WelcomeScreen />
        ) : (
          <div className="chat-message-stack">
            {messages.map((message) => (
              <MessageBubble key={message.id} message={message} />
            ))}
          </div>
        )}
        {isLoading && (
          <div
            className="assistant-loading"
            role="status"
            aria-label="Askora is preparing a response"
          >
            <span className="loading-avatar" aria-hidden="true">
              <span className="loading-dot" />
              <span className="loading-dot" />
              <span className="loading-dot" />
            </span>
            <span>Preparing a response...</span>
          </div>
        )}
      </div>
      {error && (
        <p className="chat-error-message" role="alert">
          {error}
        </p>
      )}
      <ChatInput
        onSend={onSend}
        disabled={isLoading}
        isLoading={isLoading}
        onUploadClick={onUploadClick}
      />
    </section>
  );
}
