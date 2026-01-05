#!/usr/bin/env python3
"""Convert Claude Code conversation from JSONL to readable text format."""

import json
from datetime import datetime
from pathlib import Path

def format_timestamp(ts):
    """Convert timestamp to readable format."""
    if ts:
        dt = datetime.fromtimestamp(ts / 1000)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return "Unknown time"

def extract_text_content(content):
    """Extract text from message content."""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, dict):
                if item.get('type') == 'text':
                    text_parts.append(item.get('text', ''))
                elif item.get('type') == 'tool_use':
                    tool_name = item.get('name', 'unknown')
                    text_parts.append(f"[Used tool: {tool_name}]")
                elif item.get('type') == 'tool_result':
                    text_parts.append(f"[Tool result]")
            elif isinstance(item, str):
                text_parts.append(item)
        return '\n'.join(text_parts)
    return str(content)

def convert_conversation(jsonl_path, output_path):
    """Convert JSONL conversation to readable text."""

    with open(jsonl_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    conversation = []
    message_count = 0

    for line_num, line in enumerate(lines, 1):
        if not line.strip():
            continue

        try:
            entry = json.loads(line)
            entry_type = entry.get('type', '')

            # Skip non-message entries
            if entry_type in ['summary', 'file-history-snapshot', 'plan-mode-enter', 'plan-mode-exit']:
                if entry_type == 'summary':
                    summary_text = entry.get('summary', '')
                    conversation.append(f"\n{'~'*80}")
                    conversation.append(f"SESSION SUMMARY")
                    conversation.append(f"{'~'*80}\n")
                    conversation.append(summary_text)
                    conversation.append("")
                continue

            # Extract message from entry
            msg = entry.get('message')
            if not msg:
                continue

            message_count += 1
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            timestamp_str = entry.get('timestamp', '')

            # Parse timestamp
            if timestamp_str:
                try:
                    dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                    time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    time_str = timestamp_str
            else:
                time_str = "Unknown time"

            # Extract text content
            text = extract_text_content(content)

            # Skip empty messages
            if not text or text == '[Tool result]':
                continue

            # Format based on role
            if role == 'user':
                conversation.append(f"\n{'='*80}")
                conversation.append(f"USER ({time_str})")
                conversation.append(f"{'='*80}\n")
                conversation.append(text)
                conversation.append("")
            elif role == 'assistant':
                conversation.append(f"\n{'-'*80}")
                conversation.append(f"CLAUDE ({time_str})")
                conversation.append(f"{'-'*80}\n")
                conversation.append(text)
                conversation.append("")

        except json.JSONDecodeError as e:
            conversation.append(f"\n[Error parsing line {line_num}: {e}]\n")
        except Exception as e:
            conversation.append(f"\n[Error processing line {line_num}: {e}]\n")

    # Write to output file
    output_text = '\n'.join(conversation)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("EMAIL SEARCH AGENT - CONVERSATION TRANSCRIPT\n")
        f.write("=" * 80 + "\n")
        f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Source: {jsonl_path}\n")
        f.write(f"Messages: {message_count}\n")
        f.write("=" * 80 + "\n\n")
        f.write(output_text)

    print(f"✓ Conversation exported to: {output_path}")
    print(f"✓ Processed {len(lines)} entries, extracted {message_count} messages")
    file_size = Path(output_path).stat().st_size
    print(f"✓ Output file size: {file_size:,} bytes")

    return message_count

if __name__ == "__main__":
    # Paths
    conversation_file = Path.home() / ".claude/projects/-Users-pvadlamani/05f46b8a-22d1-4ed5-bbd0-8e8d8e2b8b7c.jsonl"
    output_file = Path(__file__).parent / "CONVERSATION_TRANSCRIPT.txt"

    # Convert
    convert_conversation(conversation_file, output_file)
