# Agent Plugin

Marketplace Claude Code `agent-plugin` gồm 13 plugin:

| Plugin | Nội dung | Nguồn |
|---|---|---|
| **Agent Plugin** (`agent-plugin`) | Hook tự cài công cụ (Python, Chromium, dependency repo), nhắc "hỏi trước khi gọi API trả phí" | repo này |
| **PixelLab** (`pixellab`) | MCP `pixellab`: nhân vật, animation, tileset, map pixel art bằng AI (cần `PIXELLAB_API_KEY`) | repo này |
| **Playwright MCP** (`playwright-mcp`) | MCP `playwright`: duyệt và kiểm thử trang web bằng Chromium headless | repo này |
| **Context7** (`context7`) | MCP `context7`: tài liệu thư viện mới nhất theo đúng phiên bản (`resolve-library-id`, `query-docs`) | repo này, server của [Upstash](https://github.com/upstash/context7) |
| **Agent Sprite Forge** (`agent-sprite-forge`) | 5 skill vẽ: `generate2dsprite`, `generate2dmap`, `generate2dmedia`, `video2dsprite`, `codeart2d` | [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge), nhánh mặc định |
| **gamedev** | 83 skill làm game (router, Phaser, Godot, Unity, Unreal, UI/UX, game feel, level design, RPG, …) | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), nhánh mặc định |
| **Playwright** (`playwright`) | 3 skill của Playwright: `playwright-cli`, `playwright-component-testing`, `playwright-trace` | [microsoft/playwright](https://github.com/microsoft/playwright), nhánh mặc định |
| **Vite** (`vite`) | Skill `vite`, `vitest`, `pnpm` | chép từ [antfu/skills](https://github.com/antfu/skills) vào `plugins/vite`, GitHub Action đồng bộ hằng ngày |
| **Meowa** (`meowa`) | Skill `game-assets`: tài liệu thiết kế game, sprite pixel/HD, UI, tileset, map, animation, video, âm thanh, nhạc, lồng tiếng qua API Meowa (trả phí theo credit) | [Meowa-AI/meowa-skills](https://github.com/Meowa-AI/meowa-skills), nhánh mặc định |
| **img2threejs** (`img2threejs`) | Skill `img2threejs`: dựng lại vật thể hoặc nhân vật từ một ảnh thành model Three.js bằng code | chép từ [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs) vào `plugins/img2threejs`, GitHub Action đồng bộ hằng ngày |
| **SpriteCast** (`spritecast`) | Skill `spritecast`: sprite game đúng tỉ lệ và góc camera từ khung 3D (đồ vật isometric, nhân vật đi 8 hướng, pixel art) | chép `skills/spritecast` từ [Sunghwan0112/spritecast](https://github.com/Sunghwan0112/spritecast) vào `plugins/spritecast`, GitHub Action đồng bộ hằng ngày |
| **Impeccable** (`impeccable`) | Skill `impeccable` với 24 lệnh thiết kế giao diện (`polish`, `audit`, `critique`, `animate`, …), kèm hook kiểm tra giao diện sau mỗi lần sửa file | thư mục `plugin` của [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| **HyperFrames** (`hyperframes`) | 9 skill làm video từ HTML: animation, phụ đề, overlay, slideshow, chuyển từ Remotion | thư mục `skills` của [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) |

- Các plugin skill **tự cập nhật theo repo gốc** (không rà trước): GitHub Action
  `sync-upstreams.yml` chạy hằng ngày, ghim mỗi plugin nạp từ GitHub vào commit mới nhất có đổi phần
  skill (`sha` trong `.claude-plugin/marketplace.json`) và đổi `version` của Vite khi bản chép thay
  đổi. claude.ai nhận các push của chủ repo nhưng không thấy nhận push của `github-actions[bot]`;
  đặt secret `SYNC_PUSH_TOKEN` (fine-grained token của chủ repo, quyền Contents: read and write chỉ
  trên repo này) để workflow push bằng tài khoản chủ repo. Không có secret thì vẫn push bằng bot và
  cần bấm đồng bộ marketplace trên claude.ai. Danh sách skill của `gamedev` và
  `hyperframes` trong `marketplace.json` cũng được workflow chép lại từ marketplace của repo gốc.
- Skill `img2threejs` (gọi bằng `/img2threejs:img2threejs`) chỉ dùng thư viện chuẩn Python ≥ 3.10 và Node ≥ 18, không gọi API trả phí. Mỗi lần bản gốc đổi, workflow nâng phiên bản patch của plugin.
- Skill `spritecast` (gọi bằng `/spritecast:spritecast`) vẽ bằng OpenAI: key từ biến môi trường `OPENAI_API_KEY`, thêm `TRIPO_API_KEY` (hoặc `MESHY_API_KEY`) nếu dựng model 3D riêng cho nhân vật. Mỗi bước tốn tiền đều báo giá và chờ đồng ý. `SPRITECAST_DRAW=manual` để tự vẽ trong ứng dụng ChatGPT, không tốn phí API. Gói `playwright` mà nó cần được hook của Agent Plugin cài. Chỉ chép thư mục skill, không chép hook của họ (hook đó chỉ chuyển key từ cài đặt plugin sang biến môi trường).
- Hook của `impeccable` chạy ngoài quyền duyệt của Claude: lần đầu nó tải engine (có kiểm checksum) từ GitHub. Tắt theo dự án bằng
  `/impeccable hooks off`, hoặc biến `IMPECCABLE_HOOK_DISABLED=1`. Telemetry của nó hỏi trước khi gửi; `DO_NOT_TRACK=1` để tắt.
- `hyperframes` render trên máy, cần Node ≥ 22.19 và FFmpeg; `HEYGEN_API_KEY`, `ELEVENLABS_API_KEY` chỉ cho giọng đọc và media trả phí.
  Tắt telemetry: `npx hyperframes telemetry disable`.
- Skill `game-assets` (Meowa) gọi `https://api.meowa.ai`, key từ biến môi trường `MEOWART_API_KEY`; cần Python `requests` và `Pillow`.
- Plugin `pixellab`: MCP `https://api.pixellab.ai/mcp`, token từ biến môi trường `PIXELLAB_API_KEY`.
- Plugin `context7`: MCP từ xa `https://mcp.context7.com/mcp` của Upstash, không cần key (có giới hạn lượt gọi).
- Plugin `playwright-mcp`: `@playwright/mcp@0.0.88` qua `npx`, trình duyệt headless; script khởi động bằng Node (cần Node ≥ 20) nên chạy được cả trên Windows, không cần bash.
- Hai MCP là plugin riêng để bật, tắt và cập nhật độc lập; Agent Plugin chỉ còn hook cài đặt.
- Nguồn và giấy phép: [THIRD_PARTY.md](THIRD_PARTY.md).

## Tự cài công cụ (hook SessionStart)

Khi phiên bắt đầu hoặc được mở lại, hook kiểm tra (dưới 1 giây khi đã đủ):

- thư viện Python của skill vẽ: `pillow numpy scipy resvg-py playwright`;
- Chromium cho Playwright (`/opt/pw-browsers/chromium`, `PLAYWRIGHT_BROWSERS_PATH` hoặc thư mục cache của Playwright);
- repo trong `/home/user/*` có `package.json` mà chưa có `node_modules`.

Trong **phiên cloud** (`CLAUDE_CODE_REMOTE=true`) hook cài phần thiếu **ở chế độ nền** rồi trả về ngay:

- Repo được cài đúng theo file lock (`pnpm install --frozen-lockfile`, `yarn install --frozen-lockfile`,
  `npm ci`); không có file lock thì `npm install --no-package-lock`. Hook **không bao giờ sửa file lock**
  và không đổi pnpm/yarn toàn cục (dùng `corepack pnpm …`).
- Cài lỗi thì ghi nhận và **không thử lại** cho tới khi `package.json`/file lock đổi.
- Nhật ký: `~/.cache/agent-plugin/setup.log`; xong thì có `~/.cache/agent-plugin/setup.done` (tóm tắt).
  Claude được nhắc chờ file này trước khi chạy test; sau `/clear` hay nén ngữ cảnh mà vẫn đang cài
  thì hook nhắc lại.
- Chỉ một trình cài chạy tại một thời điểm (khoá `setup.lock.d`).

Trên **máy cá nhân** hook không cài gì, chỉ nhắc phần còn thiếu. Biến điều chỉnh:
`AGENT_PLUGIN_AUTOINSTALL=1` (cho cài ở máy cá nhân; Python cài bằng `pip --user`),
`AGENT_PLUGIN_REPO_INSTALL=0` (không cài dependency repo), `AGENT_PLUGIN_CHROMIUM=<đường dẫn>`.

MCP `playwright` (plugin `playwright-mcp`) lưu ảnh chụp và snapshot ở `~/.cache/agent-plugin/playwright-mcp`, không ghi vào repo.

Setup script của môi trường cloud vì vậy có thể để trống (`exit 0`).

## Cài cho mọi phiên

1. claude.ai → **Customize → Plugins → Add → Add marketplace** → `https://github.com/ntruong2/agent-plugin`
   (repo private: cần đã kết nối GitHub và Claude GitHub App có quyền vào repo này).
2. Bật **Agent Plugin**, **PixelLab**, **Playwright MCP**, **Context7**, **Agent Sprite Forge**, **gamedev**, **Playwright**, **Vite**, **Meowa**, **img2threejs**, **SpriteCast**, **Impeccable**, **HyperFrames**; bật **Sync automatically** nếu có.
3. Thêm biến môi trường `PIXELLAB_API_KEY` (và `MEOWART_API_KEY` nếu dùng Meowa) vào môi trường cloud (menu môi trường → Edit).

Trên máy cá nhân (CLI):

```bash
claude plugin marketplace add ntruong2/agent-plugin
claude plugin install agent-plugin@agent-plugin
claude plugin install pixellab@agent-plugin
claude plugin install playwright-mcp@agent-plugin
claude plugin install context7@agent-plugin
claude plugin install agent-sprite-forge@agent-plugin
claude plugin install gamedev@agent-plugin
claude plugin install playwright@agent-plugin
claude plugin install vite@agent-plugin
claude plugin install meowa@agent-plugin
claude plugin install img2threejs@agent-plugin
claude plugin install spritecast@agent-plugin
claude plugin install impeccable@agent-plugin
claude plugin install hyperframes@agent-plugin
```

Ghi chú: trên claude.ai bản web (chat/Cowork) hook và MCP `playwright` bị bỏ qua; chúng chạy trong
Claude Code (phiên cloud và CLI).
