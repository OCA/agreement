This module adds the "Term Dates" section to legal agreements, grouping the
signature/start/end dates together with the expiration and change notice
periods, the notification address and the termination tracking dates
(termination requested / terminated).

It also adds a review date to each agreement, computed as the end date minus
the expiration notice. A daily cron schedules a "review" activity on that date,
assigned to the responsible user of the agreement, or to the user who last
modified it when no responsible user is set.

![Agreement Form](../static/description/screenshot_form.png)