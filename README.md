# Your Anki Connector — agent skill

Teach your AI coding agent (Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Windsurf…) to work with **your
running Anki**: read decks, counts, stats and review history, edit many notes and tags in one undo step, back up the
collection, study with Anki's own scheduler, tune deck limits and FSRS.

It talks to the Anki add-on **Your Anki Connector** (an AnkiConnect fork, `127.0.0.1:8766`).

## Install

1. In Anki: **Tools › Add-ons › Get Add-ons…** → code **`345934930`** → restart Anki
   ([AnkiWeb page](https://ankiweb.net/shared/info/345934930)).
2. Install the skill (Node.js 22.20+):

   ```bash
   npx skills add lehoangphuc747/your-anki-connector-skill
   ```

   Add `-g` to install it for every project, `-a claude-code` (or `codex`, `cursor`, `opencode`…) to pick one agent.
3. Optional: the add-on also ships an MCP server; `SKILL.md` shows how to register it in each agent.

Then ask your agent things like *"how many reviews do I have today?"*, *"add the tag `verb` to every note in deck
Korean::TOPIK whose meaning starts with 'to '"*, or *"my review pile is too big, flatten it to 300 a day"*.
The skill tells the agent to back up and ask you before anything that writes.

## Tiếng Việt

Skill này dạy agent AI (Claude Code, Codex, Cursor, OpenCode…) làm việc với **Anki đang mở trên máy bạn**: đọc
deck, số thẻ, thống kê, lịch sử ôn; sửa hàng loạt note/tag trong một bước hoàn tác; sao lưu; học bằng scheduler của
Anki; chỉnh giới hạn deck và FSRS.

1. Trong Anki: **Tools › Add-ons › Get Add-ons…** → mã **`345934930`** → khởi động lại Anki.
2. Cài skill: `npx skills add lehoangphuc747/your-anki-connector-skill` (thêm `-g` để dùng cho mọi project).

Agent luôn sao lưu và hỏi bạn trước khi ghi gì vào bộ sưu tập.

## License

MIT for this skill text. The add-on itself is GPL-3.0 (fork of AnkiConnect by Alex Yatskov).
