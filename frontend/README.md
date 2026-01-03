# Todo Frontend - Phase II

Next.js 16 frontend for the Full-Stack Todo Application.

## Tech Stack

- **Framework**: Next.js 16+ (App Router)
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS 4
- **UI Components**: Shadcn/UI
- **State Management**: TanStack Query (React Query v5)
- **Form Validation**: React Hook Form + Zod
- **Toast Notifications**: Sonner
- **Icons**: Lucide React (via Shadcn)

## Project Structure

```
frontend/
├── app/
│   ├── (auth)/              # Auth pages (login, register)
│   ├── (dashboard)/         # Protected dashboard pages
│   ├── layout.tsx           # Root layout
│   ├── page.tsx             # Landing page
│   └── globals.css          # Global styles
├── components/
│   ├── ui/                  # Shadcn components
│   ├── tasks/               # Task-specific components
│   ├── auth/                # Auth-specific components
│   └── layout/              # Layout components
├── lib/
│   ├── api-client.ts        # REST API client
│   ├── auth.ts              # Auth utilities
│   └── utils.ts             # Helper functions
├── hooks/
│   ├── use-tasks.ts         # Task state management
│   └── use-auth.ts          # Auth state management
├── types/
│   └── index.ts             # TypeScript types
└── middleware.ts            # Route protection
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment Variables

```bash
# Copy example environment file
cp .env.local.example .env.local

# Edit .env.local if needed (defaults should work)
```

**Environment Variables**:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Development

### Available Scripts

```bash
# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linter
npm run lint

# Type check
npx tsc --noEmit
```

## Features

### Authentication
- User registration with validation
- Login with JWT (HTTP-Only cookies)
- Logout functionality
- Protected routes (middleware)

### Task Management
- Create tasks (title + priority: High/Medium/Low)
- View tasks (responsive cards/table)
- Complete tasks (checkbox toggle)
- Edit tasks (inline or dialog)
- Delete tasks (with confirmation)

### UX Features
- Dark/light mode toggle
- Toast notifications (Sonner)
- Optimistic UI updates
- Skeleton loaders
- Empty states with CTAs
- Responsive design (mobile-first)

## Architecture

### App Router Structure

```
app/
├── (auth)/          # Centered card layout
│   ├── login/page.tsx
│   ├── register/page.tsx
│   └── layout.tsx
├── (dashboard)/     # App shell layout
│   ├── dashboard/page.tsx
│   └── layout.tsx
└── layout.tsx       # Root (theme, fonts)
```

### State Management

- **Server State**: TanStack Query (API data caching)
- **Client State**: React useState/useReducer
- **Auth State**: React Context + middleware

### API Integration (ADR-003)

```typescript
// All requests include HTTP-Only cookies
fetch(url, { credentials: 'include' })
```

## Shadcn/UI Components

**Installed**:
- Button, Input, Card
- Dialog, Sonner (toast)
- Dropdown Menu, Skeleton
- Form, Label, Badge, Checkbox

**Add More**:
```bash
npx shadcn@latest add <component-name>
```

Browse: https://ui.shadcn.com/docs/components

## TypeScript

Strict mode enabled:
```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true
  }
}
```

## Tailwind CSS

Custom theme in `app/globals.css`:
- Dark mode support
- Custom color palette
- Responsive breakpoints

## Key Decisions

1. **HTTP-Only Cookies**: JWT tokens stored in cookies (XSS protection)
2. **TanStack Query**: Server state with optimistic updates
3. **Shadcn/UI**: Accessible, customizable components
4. **App Router**: Server components for better performance

## References

- **Spec**: `../specs/002-fullstack-web-app/spec.md`
- **Plan**: `../specs/002-fullstack-web-app/plan.md`
- **Tasks**: `../specs/002-fullstack-web-app/tasks.md`
- **ADR-003**: Phase II Full-Stack Architecture

## Next Steps

1. ✅ T005-T009: Frontend setup complete
2. ⏳ T023-T029: Build authentication UI
3. ⏳ T042-T053: Build dashboard and task UI

## Troubleshooting

### Port Already in Use
```bash
npx kill-port 3000
# Or
npm run dev -- -p 3001
```

### Clear Cache
```bash
rm -rf .next
npm install
```

---

**Version**: 1.0.0 | **Phase**: II (150 points) | **Status**: Setup Complete
