# Frontend Handoff

## API Contract

Consume `GET /health` returning `{status: string}`.

## Pages and Components

Update the service status component.

## States and Errors

Render healthy, degraded, loading, and request-error states.

## Implementation Order

Update the API client before the component.

## Acceptance Cases

Healthy and degraded payloads render their matching states.
