import { useStore } from "../../state/store";
import { canEnterEdit } from "../../state/editMode";
import { Icon } from "../../icons/Icon";

/** The header's explicit Edit action (E). Pressed = Edit mode; review is the default. */
export function EditToggle() {
  const editing = useStore((s) => s.editing);
  const setEditing = useStore((s) => s.setEditing);
  const available = useStore(canEnterEdit);
  const offline = useStore((s) => s.offline);
  const title = !available
    ? (offline ? "Editing needs `haus serve` — unavailable offline" : "Editing waits for the engine")
    : editing ? "Done editing — back to review (E)" : "Edit the model (E)";
  return (
    <button
      className={`btn edit-toggle${editing && available ? " active" : ""}`}
      aria-pressed={editing && available}
      disabled={!available}
      title={title}
      onClick={() => setEditing(!editing)}
    >
      <Icon name="edit" size={18} />
      <span>{editing && available ? "Done" : "Edit"}</span>
    </button>
  );
}
