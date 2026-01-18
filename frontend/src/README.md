# Project Structure

This document outlines the organized folder structure for the VibeTrail application.

## Directory Structure

```
src/
├── components/           # Reusable UI components
│   ├── ui/              # Basic UI components (buttons, inputs, etc.)
│   ├── layout/          # Layout components (sidebar, header, etc.)
│   ├── auth/            # Authentication components
│   └── vibe/            # Feature-specific components
├── hooks/               # Custom React hooks
├── services/            # External API calls and business logic
├── lib/                 # Utilities and configurations
├── types/               # TypeScript type definitions
├── store/               # State management
├── utils/               # Helper functions
└── app/                 # Next.js app router pages
    ├── (auth)/          # Group auth-related pages
    ├── (dashboard)/     # Group dashboard pages
    │   ├── guests/
    │   ├── venues/
    │   ├── vibe/
    │   └── recommendations/
    └── layout.tsx
```

## Component Categories

### UI Components (`components/ui/`)

- Basic, reusable UI elements
- Buttons, inputs, cards, modals, etc.
- Should be generic and not tied to specific features

### Layout Components (`components/layout/`)

- Page layout and navigation components
- Sidebar, header, footer, etc.
- Handle the overall page structure

### Auth Components (`components/auth/`)

- Authentication-related components
- Login/signup modals, auth guards, etc.

### Feature Components (`components/vibe/`)

- Feature-specific components
- Vibe selection, image upload, etc.

## File Organization Rules

1. **Components**: Group by feature/functionality
2. **Hooks**: One hook per file, descriptive names
3. **Services**: Group by external service (Firebase, API, etc.)
4. **Types**: Shared TypeScript interfaces and types
5. **Pages**: Group related pages in route groups

## Import Conventions

- Use absolute imports with `@/` prefix
- Import from specific directories: `@/components/ui/button`
- Keep imports organized and minimal
