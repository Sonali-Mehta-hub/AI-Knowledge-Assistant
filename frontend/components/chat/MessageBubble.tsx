import { BrainCircuit, UserRound } from "lucide-react";

import type { ChatMessage } from "@/types";
import SourceCitations from "./SourceCitations";

interface MessageBubbleProps {
  message: ChatMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <article
      className={`message-row message-row--${message.role}`}
      aria-label={isUser ? "Your message" : "Assistant response"}
    >
      <div className={`message-avatar message-avatar--${message.role}`}>
        {isUser ? (
          <UserRound size={17} strokeWidth={1.8} aria-hidden="true" />
        ) : (
          <BrainCircuit size={18} strokeWidth={1.8} aria-hidden="true" />
        )}
      </div>
      <div className="message-content">
        <div className="message-heading">
          <span className="message-author">{isUser ? "You" : "Askora"}</span>
          {!isUser && message.isMock && (
            <span className="mock-response-badge">
              Development mock · not AI-generated
            </span>
          )}
        </div>
        <div className={`message-bubble message-bubble--${message.role}`}>
          <p>{message.content}</p>
        </div>
        {!isUser && (
          <SourceCitations
            citations={message.citations ?? []}
            sources={message.sources ?? []}
          />
        )}
      </div>
    </article>
  );
}
