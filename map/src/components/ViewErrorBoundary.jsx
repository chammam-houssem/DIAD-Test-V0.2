import { Component } from "react";

export default class ViewErrorBoundary extends Component {
  state = { error: null };

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidUpdate(previousProps) {
    if (previousProps.resetKey !== this.props.resetKey && this.state.error) {
      this.setState({ error: null });
    }
  }

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <main className="view-error" role="alert">
        <p className="eyebrow">View unavailable</p>
        <h2>This view could not be rendered.</h2>
        <p>The workspace is still available. Change views or return to Research home.</p>
        <button type="button" onClick={this.props.onRecover}>Return to Research home</button>
      </main>
    );
  }
}
