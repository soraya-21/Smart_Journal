import { NavLink } from 'react-router-dom'
import { useAuth } from './auth/AuthContext'
import { AppRoutes } from './routes'

function NavBar() {
  const { user, logout } = useAuth()
  if (!user) return null

  return (
    <nav className="nav-bar">
      <NavLink to="/" end>
        Dashboard
      </NavLink>
      <NavLink to="/calendar">Calendar</NavLink>
      <NavLink to="/notes">Notes</NavLink>
      <span className="nav-spacer" />
      <NavLink to="/profile" className="nav-bar__email">
        {user.email}
      </NavLink>
      <button onClick={logout}>Log out</button>
    </nav>
  )
}

function App() {
  return (
    <>
      <NavBar />
      <main className="app-main">
        <AppRoutes />
      </main>
    </>
  )
}

export default App
