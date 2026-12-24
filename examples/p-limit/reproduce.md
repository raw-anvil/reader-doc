# Reproduce the p-limit comparison

## Check the behavior directly

Use Node.js 22+, npm and Git. From the reader-doc repository root, copy the test into a fresh directory. The original check used Node.js 22.23.1 and yocto-queue 1.2.1.

```sh
work=$(mktemp -d)
cp examples/p-limit/trace.mjs "$work/"
cd "$work"
git clone https://github.com/sindresorhus/p-limit.git upstream
git -C upstream checkout --detach a8a6fbec4e0e866d6d779b10889bb4f5567e70eb
cp upstream/index.js index.mjs
npm install --ignore-scripts --no-audit --no-fund yocto-queue@1.2.1
node trace.mjs
```

[The assertions](trace.mjs) hold B open with a deferred promise. They check that C runs after A rejects, that A’s caller receives the same error object, and that B is still running. Separate cases exercise queue clearing and changing the limit. The default clear case checks that the promise is still pending after the active task finishes and another event-loop turn passes.

## Repeat the model runs

These optional runs use an authenticated Claude Code account and can incur charges. We used Claude Code 2.1.358. Exact prose, timing and layout can vary. The model ID must be available to your account.

Continue in the same temporary directory. The test harness and npm dependency above stay outside the four session directories. Each session receives a copy of the same six upstream files. Only the two skill-enabled sessions receive reader-doc. No example answers are copied into session directories.

```sh
git clone https://github.com/raw-anvil/reader-doc.git repo
git -C repo checkout --detach 8f4a4f1b31c9c83d36810a28c8ed83a1702ba7fc
```

Save [explain.txt](explain.txt) and [deep.txt](deep.txt) into the temporary directory before running the following in Bash. The pinned reader-doc commit predates these examples.

```bash
set -e
tools=Skill,Read,Write,Edit,Glob,Grep
for task in explain deep; do
  for mode in without with; do
    dir="$task-$mode"
    mkdir "$dir"
    mkdir "$dir/source"
    cp upstream/{index.js,test.js,index.d.ts,package.json,readme.md,license} "$dir/source/"
    if [ "$mode" = with ]; then
      skill="$dir/.claude/skills/reader-doc"
      mkdir -p "$skill"
      cp -R repo/{SKILL.md,diagrams.md,media.md,sync.md,templates,types,scripts} "$skill/"
    fi
    (cd "$dir" && claude -p "$(cat "../$task.txt")" \
      --model claude-sonnet-5-6 --setting-sources project \
      --strict-mcp-config --no-session-persistence --output-format stream-json \
      --verbose --tools "$tools" --allowedTools "$tools") > "$dir.jsonl"
    node repo/scripts/check.mjs "$dir/output.html" --out "$dir/shots" || echo "Review checker output for $dir"
  done
done
```

Compare each pair’s model ID and tool calls with [runs.json](runs.json). Check that only the enabled session invoked the Skill tool for reader-doc and opened the matching outline. Keep raw logs private because they can contain machine-specific details. The published record keeps only selected metadata and file basenames.
