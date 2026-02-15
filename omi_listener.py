"""
Real-time Omi device listener using Bluetooth.
Transcribes audio and processes commitments in real-time.
"""
import asyncio
import os
from typing import Any
from asyncio import Queue
from dotenv import load_dotenv

from omi.bluetooth import listen_to_omi
from omi.transcribe import transcribe
from omi.decoder import OmiOpusDecoder
from extractor import CommitmentExtractor
from rich.console import Console
from rich.panel import Panel

load_dotenv()

console = Console()

# Omi device configuration
OMI_MAC = "C9DDDACB-CA1E-CDD6-7A17-59A2A5303CDA"
OMI_CHAR_UUID = "19B10001-E8F2-537E-4F6C-D104768A1214"

# Buffer for accumulating transcript
transcript_buffer = []
BUFFER_SIZE = 5  # Process every 5 transcript segments


class TranscriptProcessor:
    """Process transcripts and extract commitments in real-time."""
    
    def __init__(self):
        self.extractor = CommitmentExtractor(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        self.transcript_buffer = []
    
    def handle_transcript(self, transcript: str):
        """Handle incoming transcript from Deepgram."""
        console.print(f"📝 Transcript: {transcript}")
        
        # Add to buffer
        self.transcript_buffer.append(transcript)
        
        # Process when buffer reaches threshold
        if len(self.transcript_buffer) >= BUFFER_SIZE:
            self.process_buffer()
    
    def process_buffer(self):
        """Process accumulated transcripts for commitments."""
        if not self.transcript_buffer:
            return
        
        # Combine buffer into full transcript
        full_transcript = " ".join(self.transcript_buffer)
        console.print(Panel(f"Processing: {full_transcript}", style="cyan"))
        
        # Extract commitments
        extracted = self.extractor.extract_from_transcript(full_transcript)
        
        if extracted.commitments or extracted.emails_to_draft:
            console.print(Panel("✨ Commitments Detected!", style="bold green"))
            
            for commitment in extracted.commitments:
                console.print(f"  ✅ {commitment.task} (by {commitment.deadline})")
            
            for email in extracted.emails_to_draft:
                console.print(f"  📧 Email to {email.recipient}: {email.subject}")
            
            # TODO: Phase 2 - Create Gmail drafts
            # TODO: Phase 3 - Store in Supabase
        
        # Clear buffer
        self.transcript_buffer.clear()


def main() -> None:
    """Main entry point for Omi listener."""
    
    # Check for Deepgram API key
    deepgram_key = os.getenv("DEEPGRAM_API_KEY")
    if not deepgram_key:
        console.print("❌ Set DEEPGRAM_API_KEY environment variable", style="bold red")
        return
    
    console.print(Panel("🎧 Starting Omi Listener", style="bold green"))
    console.print(f"Device MAC: {OMI_MAC}")
    console.print(f"Characteristic UUID: {OMI_CHAR_UUID}")
    
    # Initialize components
    audio_queue: Queue[bytes] = Queue()
    decoder = OmiOpusDecoder()
    processor = TranscriptProcessor()
    
    def handle_ble_data(sender: Any, data: bytes) -> None:
        """Handle incoming Bluetooth audio data."""
        decoded_pcm: bytes = decoder.decode_packet(data)
        if decoded_pcm:
            try:
                audio_queue.put_nowait(decoded_pcm)
            except Exception as e:
                console.print(f"⚠️  Queue Error: {e}", style="yellow")
    
    async def run() -> None:
        """Run Bluetooth listener and transcription in parallel."""
        await asyncio.gather(
            listen_to_omi(OMI_MAC, OMI_CHAR_UUID, handle_ble_data),
            transcribe(
                audio_queue, 
                deepgram_key,
                on_transcript=processor.handle_transcript
            )
        )
    
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        console.print("\n👋 Stopping listener...", style="yellow")
    except Exception as e:
        console.print(f"\n❌ Error: {e}", style="bold red")


if __name__ == '__main__':
    main()
