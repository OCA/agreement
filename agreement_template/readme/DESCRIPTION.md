This module lets you prepare agreement templates and create new
agreements from them.

- A template is an agreement marked as *Is a Template?*. Templates are
  listed under Agreement \> Configuration \> Templates and only agreement
  managers can create them.
- A template has a *New Agreement* button, and the agreement lists,
  kanban views and forms get a *Create From Template* button, which asks
  for a template and a title and copies the template into a new
  agreement.
- Every agreement keeps a link to the template it was created from. The
  *Reset* button next to it copies the template content again into the
  agreement and logs this in the chatter.

For users of the *Use agreement template* group, agreements are created
from templates only: the regular *New* button is hidden for them.

This module only provides the template mechanism. Modules that add
content to agreements (for example product lines or sections) extend it,
so that their content is copied when an agreement is created from a
template and copied again on *Reset*.
