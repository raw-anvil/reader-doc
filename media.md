# Choose a format

Honor the requested medium. Keep one canonical copy and link to it elsewhere.

| Choice | HTML | Obsidian | Notion |
|---|---|---|---|
| Default use | A visual walkthrough | Personal reference | Collaborative editing |
| Destination | Requested file or local draft | Chosen vault folder | Requested parent or private draft |
| Metadata | Title and source line | Frontmatter with type, date, sources | Page properties |
| Diagrams | Inline SVG | Mermaid block | Mermaid block |
| Answer | First screen | `> [!summary]` | Callout or Markdown quote |
| Collapsible content | One level of details | `> [!note]-` | Toggle |

Copy `templates/page.html`. Set the title, language and body class, replace the main content and remove unused blocks. Keep the styles and script. Use the default layout for a single read and `<body class="toc">` for deep dives and study guides. Reserve side-by-side columns for comparisons.

Keep fonts, scripts and images local to the file so it works offline. Keep drafts private and let the user choose where to share. Mention once when a local repository has no shareable link.
