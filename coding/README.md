# Core Agent Flow

A full-stack Next.js application that helps users bring their app ideas to life with AI assistance.

## Features

- **Landing Page**: Enter your project idea and get an AI-generated structured project description
- **AI-Powered Project Generation**: Uses Gemini API to analyze and structure your ideas
- **Interactive Workspace**: Split-screen layout with:
  - AI chat interface for real-time collaboration
  - Live preview sandbox for visualizing your project

## Tech Stack

- **Framework**: Next.js 15 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **AI**: Google Gemini API
- **State**: In-memory storage (can be upgraded to Prisma/Postgres)

## Getting Started

### Prerequisites

- Node.js 18+ installed
- A Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. Clone the repository and navigate to the project directory:

```bash
cd Core-Agent-Flow
```

2. Install dependencies:

```bash
npm install
```

3. Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

4. Add your Gemini API key to `.env`:

```
GEMINI_API_KEY=your_api_key_here
```

5. Run the development server:

```bash
npm run dev
```

6. Open [http://localhost:3000](http://localhost:3000) in your browser

## Project Structure

```
Core-Agent-Flow/
├── app/
│   ├── api/
│   │   ├── chat/route.ts              # Chat endpoint
│   │   ├── createProject/route.ts     # Project creation endpoint
│   │   ├── generateProjectDescription/route.ts
│   │   └── project/[id]/route.ts      # Project data endpoint
│   ├── project/[id]/page.tsx          # Workspace page
│   ├── layout.tsx                      # Root layout
│   ├── page.tsx                        # Landing page
│   └── globals.css                     # Global styles
├── components/
│   ├── ChatInterface.tsx               # Chat UI component
│   └── Sandbox.tsx                     # Preview sandbox component
├── lib/
│   ├── gemini.ts                       # Gemini API integration
│   └── storage.ts                      # In-memory data storage
├── types/
│   └── index.ts                        # TypeScript type definitions
└── README.md
```

## API Endpoints

- `POST /api/generateProjectDescription` - Generate project description from user idea
- `POST /api/createProject` - Create a new project session
- `GET /api/project/[id]` - Get project data and chat history
- `POST /api/chat` - Send chat messages and get AI responses

## Usage

1. **Enter Your Idea**: On the landing page, describe your app idea in the text area
2. **Review Generated Description**: The AI will generate a structured project description with:
   - Project title
   - Summary
   - Recommended tech stack
   - Key features
3. **Accept or Regenerate**: You can regenerate if you're not satisfied, or accept to continue
4. **Build in Workspace**: Once accepted, you'll be redirected to the workspace where you can:
   - Chat with AI about your project
   - See live previews in the sandbox
   - Iterate on your idea

## Future Enhancements

- [ ] Database integration (Prisma + PostgreSQL)
- [ ] User authentication
- [ ] Project persistence
- [ ] Code generation and export
- [ ] Multiple sandbox environments
- [ ] Real-time collaboration
- [ ] Version control integration

## License

MIT
