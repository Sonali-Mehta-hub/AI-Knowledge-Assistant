import { BrainCircuit } from "lucide-react";

export default function WelcomeScreen() {
  return (
    <div className="chat-welcome">
      <div className="welcome-icon" aria-hidden="true">
        <BrainCircuit size={29} strokeWidth={1.6} />
      </div>
      <p className="welcome-kicker">YOUR KNOWLEDGE WORKSPACE</p>
      <h1>Your Knowledge, One Question Away.</h1>
      <p className="welcome-description">
        Ask questions and discover insights from your organization&apos;s
        knowledge base.
      </p>
    </div>
  );
}
