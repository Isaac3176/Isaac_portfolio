// What POST /hands stores, column for column (api/app/models.py).
export function PrivacyNote() {
  return (
    <p className="privacy">
      Hands are logged anonymously — board, actions and the bot's own estimate. No accounts, nothing about you.{" "}
      <span className="privacy-detail">
        Each row holds the hand number and policy version, call or fold, how long you took to decide (and whether that
        was under two seconds), the bot's bluff estimate, the cards you were shown, whether the choice was right, and
        the time. No IP address, browser details or cookies.
      </span>
    </p>
  );
}
