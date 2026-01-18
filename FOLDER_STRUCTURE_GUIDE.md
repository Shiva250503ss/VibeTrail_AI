# 📁 Recommended Folder Structure

## 🎯 New Organization (Much Clearer)

```
src/
├── app/                    # Next.js App Router pages
│   ├── api/               # API routes
│   ├── guests/            # Guest selection page
│   ├── recommendations/   # Vibe recommendations page
│   ├── storyboard/        # Storyboard page
│   ├── venues/            # Venue selection page
│   └── vibe/              # Vibe selection page
│
├── components/            # ALL React components
│   ├── ui/               # Reusable UI components (Button, Input, Modal, etc.)
│   ├── layout/           # Page layout components (Sidebar, Header, etc.)
│   ├── auth/             # Authentication components (Login, Signup, etc.)
│   └── features/         # Feature-specific components
│       ├── vibe/         # Vibe-related components
│       ├── venue/        # Venue-related components
│       └── guest/        # Guest-related components
│
├── lib/                  # Utility functions and configurations
│   ├── firebase.ts       # Firebase configuration
│   ├── utils.ts          # General utility functions
│   └── constants.ts      # App constants
│
├── hooks/                # Custom React hooks
│   ├── useCurrentUser.ts
│   ├── useVibeSelection.ts
│   └── useEventContext.ts
│
├── services/             # External API calls and data operations
│   ├── api/              # Backend API calls
│   │   ├── venues.ts
│   │   └── vibes.ts
│   ├── firebase/         # Firebase-specific services
│   │   ├── auth.ts
│   │   ├── storage.ts
│   │   └── firestore.ts
│   └── upload/           # Upload-related services
│       ├── imageUpload.ts
│       └── lazyUploadService.ts
│
├── types/                # TypeScript type definitions
│   ├── Vibe.ts
│   ├── EventContext.ts
│   └── User.ts
│
└── store/                # State management (Zustand stores)
    ├── eventStore.ts
    └── modalStore.ts
```

## 📋 What Goes Where?

### **`components/ui/`** - Reusable UI Components

- **Button**, **Input**, **Modal**, **Card**, **Avatar**
- **Purpose**: Basic building blocks used throughout the app
- **Rule**: Should work in any context, no business logic

### **`components/layout/`** - Page Structure Components

- **Sidebar**, **Header**, **Footer**, **UserProfile**
- **Purpose**: Define how pages are structured
- **Rule**: Handle layout, navigation, and page structure

### **`components/features/`** - Feature-Specific Components

- **`vibe/`**: VibeSelection, VibeFlow, VibeImageUpload
- **`venue/`**: VenueCard, VenueSearch, VenueRecommendations
- **`guest/`**: GuestCounter, GuestForm
- **Purpose**: Components specific to app features
- **Rule**: Contains business logic for specific features

### **`services/`** - External Data Operations

- **`api/`**: Backend API calls
- **`firebase/`**: Firebase-specific operations
- **`upload/`**: File upload operations
- **Purpose**: Handle all external data operations
- **Rule**: No UI, only data logic

### **`hooks/`** - Reusable React Logic

- **useCurrentUser()**, **useVibeSelection()**
- **Purpose**: Share logic between components
- **Rule**: Start with "use", can use React state

### **`lib/`** - App Configuration & Utilities

- **firebase.ts**: Firebase setup
- **utils.ts**: Helper functions
- **constants.ts**: App constants
- **Purpose**: App-wide configuration and utilities
- **Rule**: No business logic, just setup and helpers

## 🚀 Benefits of This Structure

1. **Clear Separation**: Each folder has a specific purpose
2. **Easy Navigation**: You know exactly where to find things
3. **Scalable**: Easy to add new features
4. **Team-Friendly**: Everyone understands the structure
5. **Maintainable**: Related code is grouped together

## 🔄 Migration Steps

1. **Move feature components** to `components/features/`
2. **Organize services** by type (api, firebase, upload)
3. **Group related utilities** in `lib/`
4. **Update imports** to reflect new structure
