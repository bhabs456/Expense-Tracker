# Next.js Frontend Architecture & Development Guidelines

Build the frontend application using **Next.js (App Router), TypeScript, and Tailwind CSS**.

## 1. Project Structure

All application source code must reside inside the `src/` directory.

Follow a clean, scalable, modular folder structure. Do not put application components, modules, hooks, utilities, or business logic directly in the project root.

Use the following architecture:

```text
project-root/
│
├── public/
│   ├── images/
│   ├── icons/
│   └── assets/
│
├── src/
│   ├── app/
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── register/
│   │   │
│   │   ├── (dashboard)/
│   │   │   ├── dashboard/
│   │   │   └── layout.tsx
│   │   │
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── globals.css
│   │   └── not-found.tsx
│   │
│   ├── modules/
│   │   ├── feature-name/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   ├── services/
│   │   │   ├── types/
│   │   │   ├── utils/
│   │   │   └── index.ts
│   │   │
│   │   └── another-feature/
│   │       ├── components/
│   │       ├── hooks/
│   │       ├── services/
│   │       ├── types/
│   │       ├── utils/
│   │       └── index.ts
│   │
│   ├── components/
│   │   ├── ui/
│   │   ├── common/
│   │   ├── layouts/
│   │   └── shared/
│   │
│   ├── hooks/
│   ├── lib/
│   ├── services/
│   ├── types/
│   ├── utils/
│   ├── constants/
│   ├── config/
│   └── styles/
│
├── .env.local
├── next.config.ts
├── tsconfig.json
├── package.json
└── README.md
```

## 2. Modular Feature Architecture

Every major application feature must have its own independent module inside `src/modules/`.

For example:
- Authentication
- Dashboard
- User Management
- Analytics
- Notifications
- Settings
- Any additional feature required by the application.

Each module should contain its own:
- `components/` – Feature-specific UI components.
- `hooks/` – Custom React hooks.
- `services/` – API calls and feature-specific business logic.
- `types/` – TypeScript interfaces and types.
- `utils/` – Feature-specific helper functions.
- `index.ts` – Public exports for the module.

Only create folders that are actually needed. Avoid unnecessary empty folders.

## 3. Component Organization

Follow these rules:

- Reusable components must be placed in `src/components/`.
- UI primitives such as buttons, inputs, dialogs, cards, and dropdowns belong in `src/components/ui/`.
- Shared layouts, navigation bars, sidebars, headers, and footers belong in `src/components/layouts/`.
- Components used exclusively by a particular feature must remain inside that feature's module.
- Avoid creating duplicate components.
- Keep components small, reusable, and maintainable.

## 4. Routing & Application Architecture

- Use Next.js App Router.
- Keep route files inside `src/app/`.
- Use route groups where appropriate.
- Keep `page.tsx` files lightweight.
- Move complex UI and business logic into their respective feature modules.
- Use layouts for shared application structures.
- Implement proper loading, error, and not-found states.

## 5. Coding Standards

- Use TypeScript throughout the application.
- Avoid using `any`.
- Follow consistent naming conventions.
- Use functional React components.
- Prefer Server Components by default.
- Use Client Components only when interactivity or browser-side functionality is required.
- Separate API communication from UI components.
- Use reusable hooks for shared client-side logic.
- Use absolute imports with `@/` aliases.
- Keep files focused on a single responsibility.

## 6. Styling & UI

- Use Tailwind CSS for styling.
- Maintain consistent spacing, typography, colors, and design tokens.
- Build responsive layouts for desktop, tablet, and mobile.
- Use reusable design components.
- Maintain a clean and consistent visual hierarchy.
- Avoid excessive inline styles.
- Do not duplicate styling across components when reusable classes or components can be created.

## 7. API & Data Management

- Keep API communication inside service files.
- Centralize API configuration where appropriate.
- Use environment variables for API URLs and sensitive configuration.
- Define proper TypeScript types for API requests and responses.
- Handle loading, success, empty, and error states.
- Never hardcode credentials or API secrets in frontend code.

## 8. Important Development Rules

1. Before implementing anything, inspect the existing project structure.
2. Identify all existing and planned application features.
3. Create a modular architecture based on the actual features.
4. Do not place everything inside `app/` or a single `components/` folder.
5. Do not create one massive component containing the entire application.
6. Avoid unnecessary abstraction and overengineering.
7. Keep modules independent and reusable.
8. Ensure imports and exports are clean.
9. Do not break existing functionality while restructuring.
10. Do not create placeholder modules for features that do not exist.

## 9. Final Objective

The objective is to create a production-ready, maintainable, scalable Next.js frontend.

The architecture should make it easy to:
- Add new features without modifying unrelated modules.
- Maintain individual features independently.
- Reuse UI components across the application.
- Integrate backend APIs in the future.
- Debug and test individual modules.
- Scale the application as its complexity increases.

**Important:** Prioritize clean architecture, separation of concerns, modularity, readability, and maintainability over simply making the application work.

Before writing code, analyze the existing application and propose the final folder structure. Once the structure is established, implement the frontend following these conventions.