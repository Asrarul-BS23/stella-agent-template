# Coding Standards — UI (TypeScript)

Code-style and implementation conventions for the `{{ cookiecutter.repo_slug }}-ui` repo only.
What gets built and on what stack lives in `tech-stack.md` and `project-structure.md` — this
document does not repeat it. The API has its own standards in `coding-standards-api.md`.

## File size

- Max ~200 lines per file — split if exceeded
- One component per file, named after the component
- A component that both fetches and renders a complex layout is two files: a hook and a view

## Types

- `strict: true`, and no JavaScript files in this repo
- **No `any`.** Use a union, a discriminated union, `unknown` plus a guard, or a generic.
  `unknown` is the correct type for data that has not been validated yet.
- Never write a type by hand that mirrors a Zod schema — infer it: `type X = z.infer<typeof xSchema>`
- No non-null assertion (`!`) to silence the compiler. Narrow the type or handle the absent case.
- No type assertion (`as`) to force a shape. Parse it instead.
- A closed set of values is a union of string literals, never a bare `string`
- Props interfaces are declared in the component file unless two components share them

## Naming

- Names reflect the domain, not the implementation — `escalationDetected`, `confidenceThreshold`,
  not `flag`, `mode`, `data2`
- Components are `PascalCase` and named for what they show: `ReviewQueueTable`, `DraftEditor` —
  never `Wrapper`, `Container`, `Item`
- Hooks are `camelCase` starting with `use` and named for what they return or do:
  `useReviewQueue`, `useConfirmDecision`
- Booleans read as a yes/no question: `isLoading`, `hasUnsavedChanges`, `requiresHumanReview`
- Event handlers are `handleX` in the component, `onX` in the props interface
- Files match their default export: `ReviewQueueTable.tsx`, `useReviewQueue.ts`

## Components

- Function components only
- Max ~5 props. Beyond that, pass an object or split the component.
- A component either fetches or renders — not both. Fetching lives in a hook.
- Derive during render; do not mirror a prop or query result into state
- No business logic in JSX. Compute above the `return`, or in the hook.
- Early-return the loading and error branches rather than nesting the success path in a ternary

## Data fetching

- Every request goes through the client in `src/lib/` — never a bare `fetch` in a component
- One query key factory per feature, so a cache invalidation cannot miss a key
- **Every response is parsed by a Zod schema at the boundary.** A parse failure is an error, not
  a partially-rendered screen.
- Server data lives in the query cache. Copying it into `useState` means two sources of truth.
- A mutation invalidates the queries it affects explicitly — never a blanket cache clear
- Loading and error states are handled per query, at the component that needs the data

## Error handling

- Every screen that fetches has a visible error state. A silent empty table is a bug.
- Distinguish the cases the user can act on — not found, not permitted, validation rejected —
  from the ones they cannot, and say something different for each
- Read the status and explicit fields to decide behaviour. Never parse the `message` string.
- No `catch {}` that swallows. If nothing can be done, let the error boundary take it.
- One error boundary per route, so one broken panel does not blank the app

## Forms

- React Hook Form with a Zod resolver — one schema validates both the form and the response shape
- Validation messages come from the schema, not from scattered inline checks
- Disable submit while a mutation is in flight; never rely on the user not double-clicking
- A destructive or irreversible action requires an explicit confirmation step

## State

- Server state in the query cache; client state in `useState` or context
- Context holds only what is genuinely global — the session, the theme. Not a data cache.
- No `useEffect` to synchronise state that could be derived during render
- Every `useEffect` has a cleanup when it subscribes, opens, or times anything

## Styling

- Tailwind utilities in the markup. No inline `style` unless the value is computed at runtime.
- A repeated utility run becomes a component, not a copied class string
- Spacing, colour, and radius come from the theme scale — never a magic pixel value
- Design tokens are defined once in the Tailwind config

## Accessibility

- Every interactive element is reachable and operable by keyboard
- An icon-only control has an accessible label
- Form inputs are associated with a real `<label>`
- Use the semantic element — `<button>` for actions, `<a>` for navigation. Never a `<div>` with
  an `onClick`.
- Loading and error states are announced, not conveyed by colour alone

## Security

- No credential, key, or secret in this repo. Only `VITE_`-prefixed variables exist, and every
  one of them reaches the browser.
- Never render unsanitised HTML. `dangerouslySetInnerHTML` needs a written reason in a comment.
- Do not log a response body or any subject-identifying detail to the console
- Never trust a value from the URL or from storage without validating it first

## Tests

- Vitest, with React Testing Library for components
- Query by role and accessible name. A test ID is a last resort, and its use says the markup
  needs a better role.
- Mock at the network boundary with MSW — never by stubbing the API client
- Test what the user experiences, not the implementation: no assertions on internal state or on
  how many times a hook rendered
- Test names describe the behaviour, e.g.
  `shows the human-review banner when confidence is below the threshold`

## Comments

- A component or hook gets a one-line comment only when its purpose is not obvious from its name
- Inline comments explain the WHY: a workaround, a browser quirk, an invariant a future reader
  could break by accident
- No `TODO` left in merged code — track it as an open task
