import { createContext, useEffect, useState } from "react"
import axios from "axios"

export const AuthContext = createContext()

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null)
    const [loading, setloading] = useState(true)

    useEffect(() => {
        const checkAuth = async () => {
            try {
                const res = await axios.get("/api/auth/getme", { withCredentials: true })
                if (res.data?.rows?.[0]) {
                    setUser(res.data.rows[0])
                }
            } catch {
                setUser(null)
            } finally {
                setloading(false)
            }
        }
        checkAuth()
    }, [])

    return (
        <AuthContext.Provider value={{ user, setUser, loading, setloading }}>
            {children}
        </AuthContext.Provider>
    )
}

