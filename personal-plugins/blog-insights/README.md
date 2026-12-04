# Blog Insights for Hermes

An opt-in personal notebook for the conversation-first blog. Use it when an idea is
worth keeping. Ordinary chat stays unchanged; the plugin does not make model calls,
extract anything automatically, or write to Hermes transcripts.

## Try it in a disposable profile

From this checkout, validate the plugin with the same Hermes build that runs your
gateway:

```sh
hermes plugins validate ./personal-plugins/blog-insights
```

Copy the entire `blog-insights` directory to the active test profile's
`<HERMES_HOME>/plugins/` directory, run `hermes plugins enable blog-insights` in
that profile, and restart the gateway. With this checkout's unmodified Compose
file, the default profile is mounted from the host's `~/.hermes` to `/opt/data`;
the equivalent enable/restart commands are:

```sh
docker compose exec gateway hermes plugins enable blog-insights
docker compose restart gateway
```

Use your existing authenticated Webapp. The stock Compose dashboard is a
separate surface. Keep the Webapp local or use your existing trusted access
path; nothing here requires changing listener settings or disabling auth.

## First use

Finish one synthetic chat turn. Then type these into the composer:

```text
/insight save question When should a tentative note become a durable belief?
/insight list
/insight show 1
```

- **Save** links the note to the latest eligible stored message in this chat.
  Use `/insight sources` to see the five most recent eligible text messages, then
  `/insight save example --source 42 My note` to select one explicitly.
  `idea` (the default), `question`, `example`, and `claim` are labels, not facts
  inferred by a model.
- **Show** resolves the original message on demand and displays its excerpt
  with the exact session and row IDs. The first version has no clickable
  jump-to-message control.
- **Edit** replaces only the note: `/insight edit 1 Revised note`. **Remove**
  deletes only the notebook entry: `/insight remove 1`.
- **List** shows the latest ten insights in this profile. Notes and provenance
  are stored locally under that profile's `plugin-data`; they aren't available
  on messaging channels. The database stores the note you typed, a source
  reference, and a fingerprint, not a copy of the original message.
- If the source is gone or has changed, **Show** reports it as unavailable.
  The manually written note remains until you remove it. Treat profile backups
  as private and never commit the notebook, chats, or credentials to GitHub.

Restart again and verify that the same note and source still resolve. Browser
and Docker checks are separate from the gateway-dispatch tests.

## Tests

From the repo root, inside its test environment:

```sh
python -m pytest -q personal-plugins/tests/test_blog_insights.py
```
