import React, { Component, ErrorInfo, ReactNode } from 'react';
import { RefreshCw, Home, ShieldAlert } from 'lucide-react';

interface Props {
  children: ReactNode;
  fallbackTitle?: string;
  fallbackMessage?: string;
}

interface State {
  hasError: boolean;
  error: Error | null;
  errorInfo: ErrorInfo | null;
  showDetails: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
    errorInfo: null,
    showDetails: false,
  };

  public static getDerivedStateFromError(error: Error): State {
    return {
      hasError: true,
      error,
      errorInfo: null,
      showDetails: false,
    };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error("CAFE-MH Uncaught UI Error caught by ErrorBoundary:", error, errorInfo);
    this.setState({ errorInfo });
  }

  private handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
      showDetails: false,
    });
    window.location.reload();
  };

  private handleGoHome = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
      showDetails: false,
    });
    window.location.href = '/';
  };

  public render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[360px] p-8 flex flex-col items-center justify-center text-center bg-white dark:bg-slate-950/80 rounded-2xl border border-rose-200 dark:border-rose-900/40 my-6 shadow-xl dark:shadow-2xl transition-colors duration-200">
          <div className="w-14 h-14 rounded-full bg-rose-100 dark:bg-rose-950/80 border border-rose-300 dark:border-rose-800 flex items-center justify-center text-rose-600 dark:text-rose-400 mb-4 shadow-lg shadow-rose-500/10 dark:shadow-rose-950/50">
            <ShieldAlert className="w-7 h-7" />
          </div>

          <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100 mb-1">
            {this.props.fallbackTitle || "Something went wrong in this module"}
          </h2>
          <p className="text-xs text-slate-600 dark:text-slate-400 max-w-md mb-5 leading-relaxed">
            {this.props.fallbackMessage || "An unexpected rendering error occurred. The application state has been preserved."}
          </p>

          <div className="flex items-center gap-3 mb-4">
            <button
              onClick={this.handleReset}
              className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-bold text-xs shadow-md shadow-sky-600/20 flex items-center gap-2 transition cursor-pointer active:scale-95"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Reload Application</span>
            </button>
            <button
              onClick={this.handleGoHome}
              className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 dark:bg-slate-800 dark:hover:bg-slate-700 dark:text-slate-200 font-semibold text-xs border border-slate-200 dark:border-slate-700 flex items-center gap-2 transition cursor-pointer active:scale-95"
            >
              <Home className="w-3.5 h-3.5" />
              <span>Go to Dashboard</span>
            </button>
          </div>

          <button
            onClick={() => this.setState({ showDetails: !this.state.showDetails })}
            className="text-[11px] text-slate-500 hover:text-slate-700 dark:hover:text-slate-400 underline transition cursor-pointer"
          >
            {this.state.showDetails ? "Hide Technical Details" : "View Technical Error"}
          </button>

          {this.state.showDetails && (
            <div className="mt-4 p-4 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800 text-left max-w-2xl w-full text-[11px] font-mono text-rose-700 dark:text-rose-300 overflow-x-auto space-y-2">
              <div className="font-bold text-rose-600 dark:text-rose-400">
                {this.state.error?.name}: {this.state.error?.message}
              </div>
              {this.state.error?.stack && (
                <div className="text-[10px] text-slate-600 dark:text-slate-400 whitespace-pre-wrap leading-tight">
                  {this.state.error.stack}
                </div>
              )}
            </div>
          )}
        </div>
      );
    }

    return this.props.children;
  }
}
