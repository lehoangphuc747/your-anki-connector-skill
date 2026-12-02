# Your Anki Connector — agent skill

Teach your AI coding agent (Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Windsurf…) to work with **your
running Anki**: read decks, counts, stats and review history, edit many notes and tags in one undo step, back up the
collection, study with Anki's own scheduler, tune deck limits and FSRS.

It talks to the Anki add-on **Your Anki Connector** (an AnkiConnect fork, `127.0.0.1:8766`).

The same add-on also powers **[Your Anki on Chrome](https://chromewebstore.google.com/detail/your-anki-on-chrome/ckhdgdiaapaliaeiiikbaamiplighbfi)**, a Chrome extension to study your Anki decks in a browser tab.

## Install

1. In Anki: **Tools › Add-ons › Get Add-ons…** → code **`345934930`** → restart Anki
   ([AnkiWeb page](https://ankiweb.net/shared/info/345934930)).
2. Install the skill (Node.js 22.20+):

   ```bash
   npx skills add lehoangphuc747/your-anki-connector-skill
   ```

   Add `-g` to install it for every project, `-a claude-code` (or `codex`, `cursor`, `opencode`…) to pick one agent.
   All at once:

   ```bash
   npx skills add lehoangphuc747/your-anki-connector-skill -y \
     -a antigravity -a pi -a claude-code -a codex -a hermes-agent -a opencode \
     -a kimi-code-cli -a grok -a qwen-code -a zcode
   ```

   | Agent | `-a` | Project folder | With `-g` |
   |---|---|---|---|
   | Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |
   | Pi / Oh My Pi | `pi` | `.agents/skills/` | `~/.agents/skills/` |
   | Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` |
   | Codex | `codex` | `.agents/skills/` | `~/.agents/skills/` |
   | Hermes Agent | `hermes-agent` | `.hermes/skills/` | `~/.hermes/skills/` |
   | OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` |
   | Kimi Code | `kimi-code-cli` | `.agents/skills/` | `~/.agents/skills/` |
   | Grok Build | `grok` | `.grok/skills/` | `~/.grok/skills/` |
   | Qwen Code | `qwen-code` | `.qwen/skills/` | `~/.qwen/skills/` |
   | ZCode | `zcode` | `.zcode/skills/` | `~/.zcode/skills/` |

   **Agents without skill support** (DeepSeek harness, mini-SWE-agent): install into `.agents/skills/` with
   `-a codex`, then add one line to the project's `AGENTS.md` or the agent's system prompt:
   *"Before working with Anki, read `.agents/skills/your-anki-connector/SKILL.md` and follow it."*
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

Cùng add-on này còn dùng cho extension **[Học Anki trên trình duyệt Chrome](https://chromewebstore.google.com/detail/your-anki-on-chrome/ckhdgdiaapaliaeiiikbaamiplighbfi)**: học deck Anki ngay trong tab Chrome.

## License

MIT for this skill text. The add-on itself is GPL-3.0 (fork of AnkiConnect by Alex Yatskov).
