// Edit a file behind the workflow map (an agent.yaml, a subagent prompt, a workflow) from the Desk. The backend checks
// the save like `make check`, rolls back anything that adds an error, refuses a file someone changed meanwhile and
// rebuilds the map (PUT /api/agent-files).
import { useEffect, useState, type KeyboardEvent } from 'react'
import { api, ApiError, type AgentFile } from '../api'
import { Dialog } from '../chart/Dialog'
import { Skeleton } from '../components/ui'

/** Files the editor accepts: the same rule the backend enforces (core/agent_files.py). */
export const editable = (path: unknown): path is string =>
  typeof path === 'string' && !path.includes('_schema') && /^(agents\/.+\.(yaml|md)|workflows\/[^/]+\.yaml)$/.test(path)

/** `open` false shuts the window but keeps the editor mounted, so the window can leave with its motion (the caller remounts it with a new key for the next file). */
export function FileEditor({ path, open = true, onClose, onSaved }: { path: string; open?: boolean; onClose: () => void; onSaved: () => void }) {
  const [file, setFile] = useState<AgentFile | null>(null)
  const [text, setText] = useState('')
  const [problem, setProblem] = useState<ApiError | null>(null)
  const [busy, setBusy] = useState(false)
  const [note, setNote] = useState<string | null>(null)

  const load = () => {
    setProblem(null)
    api.agentFile(path).then((f) => { setFile(f); setText(f.text) },
      (e) => setProblem(e instanceof ApiError ? e : new ApiError(String(e), 0)))
  }
  useEffect(load, [path])

  const dirty = file !== null && text !== file.text
  const save = async () => {
    if (!file || !dirty || busy) return
    setBusy(true); setProblem(null); setNote(null)
    try {
      const r = await api.saveAgentFile(path, text, file.hash)
      setFile({ ...file, text, hash: r.hash })
      setNote(r.warnings.length ? r.warnings.join(' ') : 'Saved. The checks passed and the map is rebuilt.')
      onSaved()
    } catch (e) {
      setProblem(e instanceof ApiError ? e : new ApiError(String(e), 0))
    } finally {
      setBusy(false)
    }
  }
  const close = () => { if (!dirty || window.confirm(`Discard your changes to ${path}?`)) onClose() }
  const onKey = (e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 's') { e.preventDefault(); void save() }
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close() } // ask first when there are changes
  }

  return (
    <Dialog open={open} onClose={() => { if (open) close() }} label={`Edit ${path}`} className="fe">
      <div className="fe-box" onKeyDown={onKey}>
        <header className="fe-head">
          <div>
            <p className="label">Edit {path.endsWith('.md') ? 'prompt' : 'YAML'}</p>
            <h2 className="num">{path}</h2>
          </div>
          <span className="mute">{dirty ? 'Unsaved changes' : file ? 'No changes' : ''}</span>
        </header>
        {file ? (
          <textarea className="fe-text num" value={text} spellCheck={false} autoFocus aria-label={`Contents of ${path}`}
            wrap={path.endsWith('.md') ? 'soft' : 'off'} onChange={(e) => { setText(e.target.value); setNote(null) }} />
        ) : !problem ? <div className="fe-wait"><Skeleton h={18} w="60%" /><Skeleton h={18} w="80%" /><Skeleton h={18} w="40%" /></div> : <div />}
        <footer className="fe-foot">
          <div className="fe-status" role="status" aria-live="polite">
            {problem && (
              <div className="fe-problem" role="alert">
                <p>{problem.message}</p>
                {!file && <button type="button" className="btn btn-quiet btn-sm" onClick={load}>Try again</button>}
                {problem.errors.length > 0 && <ul>{problem.errors.map((x) => <li key={x} className="num">{x}</li>)}</ul>}
              </div>
            )}
            {note && <p className="mute">{note}</p>}
            {!problem && !note && <p className="mute">Saving runs the same checks as <code>make check</code>. A change that breaks them is not kept. <kbd>⌘</kbd> <kbd>S</kbd> saves.</p>}
          </div>
          <div className="fe-actions">
            <button type="button" className="btn btn-quiet" onClick={close}>{dirty ? 'Cancel' : 'Close'}</button>
            <button type="button" className="btn btn-primary" disabled={!dirty || busy} onClick={() => void save()}>{busy ? 'Checking…' : 'Save'}</button>
          </div>
        </footer>
      </div>
    </Dialog>
  )
}
