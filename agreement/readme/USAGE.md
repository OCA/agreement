## Create an agreement

1. Go to *Agreements \> Agreements* and click *New*.
2. Enter the *Agreement Name* and the *Code*. The code must be unique per
   commercial entity and company. Agreements are displayed as
   `[code] name` everywhere. If an *Agreement Code Sequence* is configured
   in the settings, the code is read-only and assigned when you save.
3. Select the *Partner*. You can pick a contact person of a company: the
   company is then shown as *Commercial Entity* above the partner.
4. Choose the *Domain*: *Sale* for agreements with customers, *Purchase* for
   agreements with suppliers. If you select an *Agreement Type*, the domain
   of the type is applied; you can still change it.
5. Enter the *Signature Date*, *Start Date* and *End Date*.
6. Check the *Responsible*: the internal user in charge of the agreement,
   for example the one who follows its renewal. It is set to the user who
   creates the agreement and can be changed or emptied. Only internal
   users can be selected, not portal users.
7. In a multi-company setup, check the *Company* of the agreement.

![Agreement form](../static/description/screenshot_form.png)

Changes to the code, name, partner, responsible, domain and dates are
tracked in the chatter, where you can also log notes, send messages and
schedule activities.

## Find agreements

The agreement list can be searched by name or code and by partner. The
*My Agreements* filter shows the agreements you are responsible for. The
*Sale* and *Purchase* filters restrict the list to one domain, and the
*Archived* filter shows archived agreements. Group the list by partner,
responsible, commercial entity, signature date or domain. The *Commercial Entity* column
is optional and can be shown from the column selector.

![Agreement list grouped by commercial entity](../static/description/screenshot_list.png)

On the partner form, the *Agreements* smart button shows the number of
agreements linked directly to that partner and opens them. A new agreement
created from there is pre-filled with the partner. The smart button can
also include the agreements of the partner's contacts, see *Configuration*.

![Agreements smart button on the partner form](../static/description/screenshot_partner.png)

## Duplicate and archive agreements

- *Actions \> Duplicate* copies an agreement. As the code must be unique,
  the copy gets the code of the original followed by *(copy)*, or the
  next number if an *Agreement Code Sequence* is configured.
- *Actions \> Archive* hides an agreement without deleting it. Archived
  agreements are shown with the *Archived* filter and can be unarchived
  from there.

## Agreement templates

Templates are agreements used as a starting point for new agreements. They
do not require a partner and are not shown in the main agreement list.

1. Go to *Agreements \> Configuration \> Templates* and create a template,
   or tick *Is a Template?* on an existing agreement.
2. To create an agreement from a template, open the template and use
   *Actions \> Duplicate*. The copy is a regular agreement: the template
   flag is not copied. Rename it, set the code and the partner.
