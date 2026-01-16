import axios from "axios";

const apiLocal = axios.create({
  baseURL: "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

const addErrorInterceptor = (axiosInstance) => {
  axiosInstance.interceptors.response.use(
    (response) => response,
    (error) => {
      console.error("Error en la API:", error.response?.data || error.message);
      return Promise.reject(error);
    }
  );
};

addErrorInterceptor(apiLocal);

export { apiLocal};
export default apiLocal;
