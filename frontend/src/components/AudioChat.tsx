import React, { useState } from "react";

import { AudioPlayback } from "@/components/AudioPlayback";
import ArrowUpIcon from "@/components/icons/ArrowUpIcon";
import MicIcon from "@/components/icons/MicIcon";
import { Button } from "@/components/ui/Button";
import { cn } from "@/components/ui/utils";

interface AudioChatProps {
  startRecording: () => Promise<void>;
  stopRecording: () => Promise<Int16Array<ArrayBuffer>>;
  sendAudioMessage: (audio: Int16Array<ArrayBuffer>) => void;
  isReady: boolean;
  frequencies: number[];
  microphoneError?: string | null;
  retryMicrophoneAccess?: () => Promise<void>;
}

const AudioChat = ({
  isReady = true,
  startRecording,
  stopRecording,
  sendAudioMessage,
  frequencies,
  microphoneError,
  retryMicrophoneAccess,
}: AudioChatProps) => {
  const [isRecording, setIsRecording] = useState(false);

  async function toggleRecording() {
    if (isRecording) {
      const audio = await stopRecording();
      sendAudioMessage(audio);
      setIsRecording(false);
    } else {
      await startRecording();
      setIsRecording(true);
    }
  }

  // Show microphone error state
  if (microphoneError) {
    return (
      <div className="flex flex-col items-center gap-3 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
        <div className="flex items-center gap-2 text-yellow-800">
          <MicIcon />
          <span className="text-sm font-medium">Microphone Access Required</span>
        </div>
        <p className="text-xs text-yellow-700 text-center">{microphoneError}</p>
        {retryMicrophoneAccess && (
          <Button
            variant="outline"
            size="sm"
            onClick={retryMicrophoneAccess}
            className="text-xs"
          >
            Retry Microphone Access
          </Button>
        )}
        <div className="text-xs text-yellow-600 text-center">
          <p>To fix this:</p>
          <ol className="list-decimal list-inside mt-1 space-y-1">
            <li>Click the microphone icon in your browser's address bar</li>
            <li>Select "Allow" for microphone access</li>
            <li>Refresh the page</li>
          </ol>
        </div>
      </div>
    );
  }

  return (
    <Button
      variant="outline"
      size="iconSmall"
      disabled={!isReady}
      aria-label={isRecording ? "Stop Recording" : "Start Recording"}
      className={cn(
        `mb-1 me-1 [&_svg]:size-5`,
        isRecording
          ? "mr-4 bg-red-100 w-full h-full absolute top-0 left-0 z-10 flex justify-end px-4 hover:bg-red-200"
          : "mr-0 border-2 border-gray-100 hover:text-black hover:bg-gray-300 hover:border-gray-300"
      )}
      onClick={toggleRecording}
    >
      {isRecording ? (
        <div className="flex w-full justify-between items-center gap-4 h-full">
          <AudioPlayback
            playbackFrequencies={frequencies}
            itemClassName="bg-red-400 w-[4px] sm:w-[6px]"
            className="gap-[3px] w-full"
            height={36}
          />
          <Button variant="stop" size="iconSmall" asChild className="mr-2">
            <div className="!size-6 h-8 w-8 p-4">
              <ArrowUpIcon />
            </div>
          </Button>
        </div>
      ) : (
        <MicIcon />
      )}
    </Button>
  );
};

export default AudioChat;
