import request from './request'

export const login = (username, password) => request.post('/auth/login', { username, password })
export const getMe = () => request.get('/auth/me')
export const changePassword = (old_password, new_password) => request.put('/auth/password', { old_password, new_password })
