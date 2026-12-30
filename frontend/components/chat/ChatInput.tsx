"use client";

import {
  useRef,
  useState,
  type FormEvent,
  type KeyboardEvent,
} from "react";
import { ArrowUp, Paperclip } from "lucide-react";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  isLoading?: boolean;
  onUploadClick?: () => void;
}

export default function ChatInput({
  onSend,
  disabled = false,
  isLoading = false,
  onUploadClick,
}: ChatInputProps) {
  const [draft, setDraft] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const isDisabled = disabled || isLoading;

  function submitMessage() {
    const message = draft.trim();
    if (!message || isDisabled) {
      return;
    }

    onSend(message);
    setDraft("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.scrollTop = 0;
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    submitMessage();
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (
      event.key === "Enter" &&
      !event.shiftKey &&
      !event.nativeEvent.isComposing
    ) {
      event.preventDefault();
      submitMessage();
    }
  }

  return (
    <form className="chat-input-form" onSubmit={handleSubmit}>
      <label className="visually-hidden" htmlFor="chat-message-input">
        Ask a question
      </label>
      <textarea
        ref={textareaRef}
        id="chat-message-input"
        className="chat-textarea"
        value={draft}
        onChange={(event) => {
          setDraft(event.currentTarget.value);
          event.currentTarget.style.height = "auto";
          event.currentTarget.style.height = `${Math.min(event.currentTarget.scrollHeight, 160)}px`;
        }}
        onKeyDown={handleKeyDown}
        placeholder="Ask a question about your knowledge base..."
        rows={1}
        disabled={isDisabled}
      />
      <div className="chat-input-toolbar">
        <div className="chat-input-hint">
          <span>Enter to send</span>
          <span aria-hidden="true">·</span>
          <span>Shift + Enter for a new line</span>
        </div>
        <div className="chat-input-actions">
          {onUploadClick && (
            <button
              className="chat-upload-button"
              type="button"
              onClick={onUploadClick}
              disabled={isDisabled}
              aria-label="Upload a document"
              title="Upload a document"
            >
              <Paperclip size={17} aria-hidden="true" />
            </button>
          )}
          <button
            className="chat-send-button"
            type="submit"
            disabled={isDisabled || !draft.trim()}
            aria-label={isLoading ? "Waiting for response" : "Send message"}
            title="Send message"
          >
            {isLoading ? (
              <span className="send-button-spinner" aria-hidden="true" />
            ) : (
              <ArrowUp size={18} strokeWidth={2.2} aria-hidden="true" />
            )}
          </button>
        </div>
      </div>
    </form>
  );
}
