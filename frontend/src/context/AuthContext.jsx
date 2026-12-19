import {createContext,useContext,useState} from 'react'; import api from '../services/api';
const AuthContext=createContext(null);
export function AuthProvider({children}){const [authenticated,setAuthenticated]=useState(!!localStorage.getItem('access'));
 const login=async(username,password)=>{const {data}=await api.post('/auth/login/',{username,password});localStorage.setItem('access',data.access);localStorage.setItem('refresh',data.refresh);setAuthenticated(true);};
 const logout=()=>{localStorage.removeItem('access');localStorage.removeItem('refresh');setAuthenticated(false);};
 return <AuthContext.Provider value={{authenticated,login,logout}}>{children}</AuthContext.Provider>;}
export const useAuth=()=>useContext(AuthContext);
