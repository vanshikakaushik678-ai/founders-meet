'use client'

import {FormEvent, useEffect, useState} from 'react'
import {Business, BusinessInput, createBusiness, listMyBusinesses, updateBusiness} from './api'

const boxes: [keyof BusinessInput, string, number, number?][] = [
  ['business_name', 'Business name', 150],
  ['industry', 'Industry', 100],
  ['location', 'Location', 100],
  ['website', 'Website', 255],
  ['cin', 'CIN (optional, 21 characters)', 21, 21],
  ['gstin', 'GSTIN (optional, 15 characters)', 15, 15],
]

export default function MyBusinesses({token, notify}: {token: string; notify: (text: string) => void}) {
  const [list, setList] = useState<Business[]>([])
  const [editing, setEditing] = useState<Business | 'new' | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    listMyBusinesses(token)
      .then(setList)
      .catch(problem => setError((problem as Error).message))
      .finally(() => setLoading(false))
  }, [token])

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const input = Object.fromEntries(new FormData(event.currentTarget)) as unknown as BusinessInput
    setBusy(true)
    setError('')

    try {
      if (editing === 'new') {
        const created = await createBusiness(token, input)
        setList(old => [created, ...old])
        notify('Business saved to your account')
      } else if (editing) {
        const updated = await updateBusiness(token, editing.id, input)
        setList(old => old.map(item => (item.id === updated.id ? updated : item)))
        notify('Business updated')
      }
      setEditing(null)
    } catch (problem) {
      setError((problem as Error).message)
    } finally {
      setBusy(false)
    }
  }

  const current = editing && editing !== 'new' ? editing : null

  return (
    <section>
      <h3>My businesses</h3>
      {loading && <p>Loading...</p>}
      {!loading && !list.length && !error && <p>You have not added a business yet.</p>}
      {list.map(item => (
        <article key={item.id}>
          <h4>{item.business_name}</h4>
          <small>{[item.industry, item.location].filter(Boolean).join(' · ')}</small>
          <p>{item.description}</p>
          <button className="soft" onClick={() => setEditing(item)}>
            Edit
          </button>
        </article>
      ))}
      {error && <p role="alert">{error}</p>}
      {editing ? (
        <form className="stack" key={current?.id ?? 'new'} onSubmit={save}>
          {boxes.map(([name, label, max, min]) => (
            <label key={name}>
              {label}
              <input
                name={name}
                maxLength={max}
                minLength={min}
                required={name === 'business_name'}
                defaultValue={current?.[name] ?? ''}
              />
            </label>
          ))}
          <label>
            Description
            <textarea name="description" maxLength={500} defaultValue={current?.description ?? ''} />
          </label>
          <button className="primary" disabled={busy}>
            {busy ? 'Saving...' : 'Save business'}
          </button>
          <button className="borderBtn" type="button" onClick={() => setEditing(null)}>
            Cancel
          </button>
        </form>
      ) : (
        <button className="primary" onClick={() => setEditing('new')}>
          Add a business
        </button>
      )}
    </section>
  )
}
