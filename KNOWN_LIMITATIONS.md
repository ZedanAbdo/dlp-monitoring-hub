# Known Limitations

## MVP Constraints

- Authentication is mock-based for local development. Real SSO and identity-provider group mapping are not implemented yet.
- SQLite is used for simplicity, so concurrency and production-scale workload expectations are intentionally limited.
- CSV ingestion is the only supported input path today. API and webhook ingestion are not wired yet.
- Manual triage is supported, but there is no full audit log history of every field change.
- Weekly reporting is operational and explicit, but it is still lightweight and not intended as a full analytics layer.

## UX Gaps

- The frontend is optimized for laptop-sized internal use and has only modest small-screen support.
- The Cases page supports creation and viewing, but not full inline editing or bulk management.
- There is no dedicated frontend reports page wired into navigation in the current MVP snapshot.
- Toasts and inline messages are intentionally simple and not centralized into a global notification system.

## Operational Limits

- Demo startup scripts assume local `python`, `pip`, and `npm` availability.
- Seed data resets the local SQLite database in demo mode, so it should be treated as disposable data.
- Risk scoring is transparent and rules-based, but intentionally simple and not tuned for production policy nuance.

## Testing Limits

- Tests focus on key MVP behaviors and do not yet cover every route or every frontend page.
- Browser-level end-to-end automation is not included.
