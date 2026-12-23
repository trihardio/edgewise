import './lib/oldkeys' // first: moves saved values to their new names before anything reads them
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles/base.css'
import App from './App'
import { startSelectionInk } from './lib/motion'

startSelectionInk()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
