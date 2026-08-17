import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "@/services/auth.service";

export function Signup() {
    const navigate = useNavigate();
    const [state, setState] = useState({
        email: "",
        password: "",
        password_confirmation: "",
    });
    const [error, setError] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");

        try {
            const response = await authService.signup({
                email: state.email,
                password: state.password,
                password_confirmation: state.password_confirmation,
            });

            if (response?.error) {
                setError(response.error);
                return;
            }

            if (response?.access_token) {
                authService.saveUser({ id: response.id, email: response.email });
            }

            navigate("/");
        } catch (err) {
            console.error(err);
            setError("Unable to create account. Please try again.");
        }
    };

    return (
        <section className="min-h-screen">
            <div className="flex flex-col md:flex-row">
                <div className="hidden md:h-screen w-full md:w-1/2 md:flex items-center justify-center">
                    <img
                        src="https://i.pinimg.com/originals/1b/60/22/1b602231a05c7a50fec7ebe8979035ae.png"
                        loading="lazy"
                    />
                </div>
                <div className="w-full md:w-1/2 flex justify-center items-center">
                    <form
                        onSubmit={handleSubmit}
                        className="shadow-xl rounded-xl w-full max-w-[400px] px-8 py-8 inline-flex flex-col items-center"
                    >
                        <Link
                            to="/"
                            className="mb-16 text-2xl text-center uppercase block text-gray-500"
                        >
                            Sign Up
                        </Link>

                        <div className="flex flex-col py-2 mb-4 w-full">
                            <label className="font-bold">Email</label>
                            <input
                                type="email"
                                className="input py-2 outline-none border-b-2"
                                placeholder="Email@example.com"
                                value={state.email}
                                onChange={(e) => setState({ ...state, email: e.target.value })}
                            />
                        </div>

                        <div className="flex flex-col py-2 mb-4 w-full">
                            <label className="font-bold">Password</label>
                            <input
                                className="input py-2 outline-none border-b-2"
                                type="password"
                                placeholder="*****"
                                value={state.password}
                                onChange={(e) => setState({ ...state, password: e.target.value })}
                            />
                        </div>

                        <div className="flex flex-col py-2 mb-6 w-full">
                            <label className="font-bold">Confirm Password</label>
                            <input
                                className="input py-2 outline-none border-b-2"
                                type="password"
                                placeholder="*****"
                                value={state.password_confirmation}
                                onChange={(e) => setState({ ...state, password_confirmation: e.target.value })}
                            />
                        </div>

                        {error && (
                            <p className="text-red-500 text-sm mb-4 w-full text-left">{error}</p>
                        )}

                        <button
                            type="submit"
                            className="btn bg-yellow-500 text-white rounded-lg w-32"
                        >
                            Register
                        </button>

                        <Link to="/login" className="block text-center w-full mt-6 text-gray-600">
                            Already have an account?
                        </Link>
                    </form>
                </div>
            </div>
        </section>
    );
}
