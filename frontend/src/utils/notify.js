import toast from "react-hot-toast";
import { errorMessage } from "./api";

export const notifySuccess = (text) => toast.success(text);

export const notifyError = (error, fallback) => toast.error(errorMessage(error, fallback));
