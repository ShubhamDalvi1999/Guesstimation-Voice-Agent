"use client";

import AudioChat from "@/components/AudioChat";
import { ChatHistory } from "@/components/ChatDialog";
import { Composer } from "@/components/Composer";
import { Header } from "@/components/Header";
import { MarkdownDownload, MarkdownPreview } from "@/components/MarkdownDownload";
import { useAudio } from "@/hooks/useAudio";
import { useWebsocket } from "@/hooks/useWebsocket";
import { useState, useEffect } from "react";

import "./styles.css";

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [currentSessionId, setCurrentSessionId] = useState<string | undefined>();
  const [showMarkdownTools, setShowMarkdownTools] = useState(false);

  const {
    isReady: audioIsReady,
    playAudio,
    startRecording,
    stopRecording,
    stopPlaying,
    frequencies,
    playbackFrequencies,
    microphoneError,
    retryMicrophoneAccess,
  } = useAudio();
  const {
    isReady: websocketReady,
    sendAudioMessage,
    sendTextMessage,
    history: messages,
    resetHistory,
    isLoading,
    agentName,
  } = useWebsocket({
    onNewAudio: playAudio,
  });

  function handleSubmit() {
    setPrompt("");
    sendTextMessage(prompt);
  }

  async function handleStopPlaying() {
    await stopPlaying();
  }

  const handleReset = () => {
    resetHistory();
    setCurrentSessionId(undefined);
    setShowMarkdownTools(false);
  };

  // Detect when markdown is created in assistant messages
  useEffect(() => {
    if (messages.length > 0) {
      const lastMessage = messages[messages.length - 1];
      if (lastMessage.type === "message" && lastMessage.role === "assistant") {
        let content = "";
        if (Array.isArray(lastMessage.content)) {
          const textContent = lastMessage.content.find(item => item.type === "output_text");
          if (textContent) {
            content = textContent.text;
          }
        } else if (typeof lastMessage.content === "string") {
          content = lastMessage.content;
        }
        
        // Check if markdown was created and extract session ID
        if (content.toLowerCase().includes("markdown") && content.toLowerCase().includes("session id")) {
          console.log("Markdown creation detected, searching for session ID...");
          console.log("Content:", content);
          
          // Extract session ID from the message - more flexible pattern
          const sessionMatch = content.match(/session id[:\s-]*([a-f0-9]{24})/i);
          if (sessionMatch) {
            console.log("Session ID found:", sessionMatch[1]);
            setCurrentSessionId(sessionMatch[1]);
            setShowMarkdownTools(true);
          } else {
            console.log("No session ID found in content");
          }
        }
      }
    }
  }, [messages]);

  return (
    <div className="w-full h-dvh flex flex-col items-center">
      <Header
        agentName={agentName ?? ""}
        playbackFrequencies={playbackFrequencies}
        stopPlaying={handleStopPlaying}
        resetConversation={handleReset}
      />
      
      <ChatHistory messages={messages} isLoading={isLoading} />
      
      {/* Markdown Tools Section */}
      {showMarkdownTools && currentSessionId && (
        <div className="w-full max-w-2xl px-5 py-4 border-t bg-gray-50">
          <div className="flex flex-col gap-4">
            <h3 className="text-lg font-semibold text-gray-800">Markdown Export</h3>
            <p className="text-sm text-gray-600">
              💡 <strong>Tip:</strong> Ask the assistant to "create markdown from this conversation" to generate the analysis file first.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <MarkdownDownload 
                sessionId={currentSessionId} 
                onDownload={() => console.log("Markdown downloaded")}
              />
              <MarkdownPreview sessionId={currentSessionId} />
            </div>
          </div>
        </div>
      )}
      
      {/* Manual Session ID Input */}
      {!showMarkdownTools && (
        <div className="w-full max-w-2xl px-5 py-4 border-t bg-gray-50">
          <div className="flex flex-col gap-4">
            <h3 className="text-lg font-semibold text-gray-800">Manual Markdown Download</h3>
            <p className="text-sm text-gray-600">
              If you have a session ID from the assistant's response, enter it here:
            </p>
            <div className="flex gap-2">
              <input
                type="text"
                placeholder="Enter session ID (e.g., 68ab64eb8439c2aa11c02172)"
                className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                onChange={(e) => {
                  const sessionId = e.target.value.trim();
                  if (sessionId && sessionId.length === 24) {
                    setCurrentSessionId(sessionId);
                    setShowMarkdownTools(true);
                  }
                }}
              />
            </div>
          </div>
        </div>
      )}
      
      <Composer
        prompt={prompt}
        setPrompt={setPrompt}
        onSubmit={handleSubmit}
        isLoading={isLoading}
        audioChat={
          <AudioChat
            frequencies={frequencies}
            isReady={websocketReady && audioIsReady}
            startRecording={startRecording}
            stopRecording={stopRecording}
            sendAudioMessage={sendAudioMessage}
            microphoneError={microphoneError}
            retryMicrophoneAccess={retryMicrophoneAccess}
          />
        }
      />
    </div>
  );
}
