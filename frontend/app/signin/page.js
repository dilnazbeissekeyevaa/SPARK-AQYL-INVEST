import Header from "@/components/Header";
import AuthForm from "@/components/AuthForm";

export const metadata = { title: "Sign in — Aqyl Invest" };

export default function SignIn() {
  return (<><Header /><AuthForm mode="signin" /></>);
}
