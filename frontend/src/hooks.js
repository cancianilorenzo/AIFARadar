import { useEffect, useState } from 'react'

export function useRequest(factory, deps) {
  const [state, setState] = useState({ loading: true, data: null, error: null })
  useEffect(() => {
    const controller = new AbortController()
    setState({ loading: true, data: null, error: null })
    factory(controller.signal).then(data => setState({ loading: false, data, error: null })).catch(error => {
      if (error.name !== 'AbortError') setState({ loading: false, data: null, error })
    })
    return () => controller.abort()
  }, deps)
  return state
}

export function useDebounced(value, delay = 300) {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => { const id = setTimeout(() => setDebounced(value), delay); return () => clearTimeout(id) }, [value, delay])
  return debounced
}
