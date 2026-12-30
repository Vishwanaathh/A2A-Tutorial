# Lesson 4: On the wire

The SDK is a convenience. A2A itself is JSON over HTTP, so you can speak it from anything.

```bash
python examples/01_echo_agent.py     # terminal 1
python examples/03_raw_http.py       # terminal 2
```

## The request

`POST` to the URL in the card, with the header `A2A-Version: 1.0`.

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "SendMessage",
  "params": {
    "message": {
      "messageId": "a-unique-id",
      "role": "ROLE_USER",
      "parts": [{"text": "Hello, agent!"}]
    }
  }
}
```

## The response

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "message": {
      "messageId": "another-id",
      "contextId": "conversation-id",
      "role": "ROLE_AGENT",
      "parts": [{"text": "You said: Hello, agent!"}]
    }
  }
}
```

`result` holds either a `message` or a `task`.

## Main methods

| Method | Purpose |
|--------|---------|
| `SendMessage` | Send and wait for the answer. |
| `SendStreamingMessage` | Send and receive updates as they happen. |
| `GetTask` | Look up a task. |
| `ListTasks` | List tasks. |
| `CancelTask` | Ask the server to stop. |
| `SubscribeToTask` | Reconnect to a running task's updates. |

## Version differences

Much material online describes version 0.3, which used names like `message/send`,
roles like `"user"`, and a `kind` field in parts. A 1.0 server rejects these.
If you leave out the `A2A-Version` header, this SDK assumes 0.3 and returns
`VERSION_NOT_SUPPORTED`. Try it: delete the header in `03_raw_http.py`.
