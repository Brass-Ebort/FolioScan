package es.folioscan.app;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Modular registry for built-in and optional PDF Manager operations.
 * Future optional extensions (e.g. PDF-to-Word) can register a ToolSpec without
 * changing the main PDF Manager layout.
 */
public final class ToolRegistry {

  public static final class ToolSpec {
    public final String id;
    public final String title;
    public final boolean optional;
    public final Runnable action;

    public ToolSpec(String id, String title, boolean optional, Runnable action) {
      if (id == null || id.trim().isEmpty() || title == null || title.trim().isEmpty()) {
        throw new IllegalArgumentException("ToolSpec requires id and title");
      }
      this.id = id;
      this.title = title;
      this.optional = optional;
      this.action = action;
    }
  }

  private final List<ToolSpec> tools = new ArrayList<>();

  public void register(ToolSpec spec) {
    for (ToolSpec existing : tools) {
      if (existing.id.equals(spec.id)) {
        throw new IllegalArgumentException("Duplicate tool id: " + spec.id);
      }
    }
    tools.add(spec);
  }

  public List<ToolSpec> all() {
    return Collections.unmodifiableList(tools);
  }
}
