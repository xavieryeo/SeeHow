import {
  autoUpdate,
  flip,
  FloatingPortal,
  offset,
  safePolygon,
  shift,
  useDismiss,
  useFloating,
  useFocus,
  useHover,
  useInteractions,
  useRole,
} from "@floating-ui/react";
import {
  useId,
  useRef,
  useState,
  type ComponentPropsWithoutRef,
  type ComponentPropsWithRef,
  type ReactNode,
} from "react";

type ButtonProps = ComponentPropsWithRef<"button"> & {
  loading?: boolean;
  variant?: "default" | "primary";
};

export function Button({
  loading = false,
  variant = "default",
  disabled,
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      data-variant={variant}
      {...props}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
    />
  );
}

export function IconButton({
  label,
  children,
  ...props
}: ButtonProps & { label: string }) {
  return (
    <Button {...props} className="icon-button" aria-label={label} title={label}>
      <span aria-hidden="true">{children}</span>
    </Button>
  );
}

export function TextField({
  label,
  error,
  ...props
}: Omit<ComponentPropsWithoutRef<"input">, "id" | "type"> & {
  label: string;
  error?: string;
}) {
  const id = useId();
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input
        {...props}
        id={id}
        type="text"
        aria-invalid={Boolean(error) || undefined}
        aria-describedby={
          [props["aria-describedby"], error && id + "-error"]
            .filter(Boolean)
            .join(" ") || undefined
        }
      />
      {error && (
        <span className="field-error" id={id + "-error"}>
          {error}
        </span>
      )}
    </div>
  );
}

export function Switch({
  label,
  ...props
}: Pick<
  ComponentPropsWithoutRef<"input">,
  "checked" | "onChange" | "disabled"
> & {
  label: string;
}) {
  return (
    <label className="switch">
      <input {...props} type="checkbox" role="switch" />
      {label}
    </label>
  );
}

export function Tooltip({ label, text }: { label: string; text: string }) {
  const [open, setOpen] = useState(false);
  const { refs, floatingStyles, context } = useFloating({
    open,
    onOpenChange: setOpen,
    placement: "top",
    middleware: [offset(4), flip(), shift({ padding: 4 })],
    whileElementsMounted: autoUpdate,
  });
  const hover = useHover(context, { handleClose: safePolygon() });
  const focus = useFocus(context, { visibleOnly: false });
  const dismiss = useDismiss(context);
  const role = useRole(context, { role: "tooltip" });
  const { getReferenceProps, getFloatingProps } = useInteractions([
    hover,
    focus,
    dismiss,
    role,
  ]);
  return (
    <>
      <Button ref={refs.setReference} {...getReferenceProps()}>
        {label}
      </Button>
      {open && (
        <FloatingPortal>
          <span
            ref={refs.setFloating}
            className="tooltip"
            style={floatingStyles}
            {...getFloatingProps()}
          >
            {text}
          </span>
        </FloatingPortal>
      )}
    </>
  );
}

export function Tabs({
  label,
  items,
}: {
  label: string;
  items: readonly [
    { label: string; content: ReactNode },
    ...{ label: string; content: ReactNode }[],
  ];
}) {
  const id = useId();
  const [active, setActive] = useState(0);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);

  return (
    <>
      <div className="tab-list" role="tablist" aria-label={label}>
        {items.map((item, index) => (
          <button
            type="button"
            role="tab"
            key={item.label}
            id={id + "-tab-" + index}
            ref={(element) => {
              tabs.current[index] = element;
            }}
            aria-controls={id + "-panel-" + index}
            aria-selected={active === index}
            tabIndex={active === index ? 0 : -1}
            onClick={() => setActive(index)}
            onKeyDown={(event) => {
              const destinations: Record<string, number> = {
                ArrowLeft: (index + items.length - 1) % items.length,
                ArrowRight: (index + 1) % items.length,
                Home: 0,
                End: items.length - 1,
              };
              if (!Object.hasOwn(destinations, event.key)) return;
              event.preventDefault();
              const next = destinations[event.key];
              setActive(next);
              tabs.current[next]?.focus();
            }}
          >
            {item.label}
          </button>
        ))}
      </div>
      {items.map((item, index) => (
        <div
          key={item.label}
          role="tabpanel"
          id={id + "-panel-" + index}
          aria-labelledby={id + "-tab-" + index}
          hidden={active !== index}
          tabIndex={0}
        >
          {item.content}
        </div>
      ))}
    </>
  );
}
