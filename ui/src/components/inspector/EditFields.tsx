import { createContext, useContext, type CSSProperties, type ReactNode } from "react";

// Whether the inspector's write controls are live: false outside Edit mode (hooks/useCanEdit)
// and on a params-generated element. Only the controls sit in <EditFields>; facts, schedule
// badges, junction and opening links stay outside it and work in review mode too.
export const EditLockContext = createContext(false);

export function EditFields({ children, style }: { children: ReactNode; style?: CSSProperties }) {
  const locked = useContext(EditLockContext);
  // One fieldset disables every control natively and can't drift as fields are added.
  return (
    <fieldset className={locked ? "inspector-readonly-fields" : "inspector-edit-fields"} disabled={locked} style={style}>
      {children}
    </fieldset>
  );
}
