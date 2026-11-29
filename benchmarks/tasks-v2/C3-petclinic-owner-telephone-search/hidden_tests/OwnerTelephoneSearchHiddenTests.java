package org.springframework.samples.petclinic.owner;

import static org.assertj.core.api.Assertions.assertThat;

import java.net.URI;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.restclient.RestTemplateBuilder;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.SpringBootTest.WebEnvironment;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.RequestEntity;
import org.springframework.http.ResponseEntity;
import org.springframework.web.client.DefaultResponseErrorHandler;
import org.springframework.web.client.RestTemplate;

/**
 * Hidden acceptance tests for task C3 (owner search by telephone), against the real H2
 * seed data. Works whether or not the HTTP client follows redirects.
 */
@SpringBootTest(webEnvironment = WebEnvironment.RANDOM_PORT)
class OwnerTelephoneSearchHiddenTests {

	@LocalServerPort
	int port;

	@Autowired
	private RestTemplateBuilder builder;

	private ResponseEntity<String> get(String pathAndQuery) {
		RestTemplate template = builder.errorHandler(new DefaultResponseErrorHandler() {
			@Override
			public boolean hasError(org.springframework.http.client.ClientHttpResponse response) {
				return false;
			}
		}).build();
		return template.exchange(RequestEntity.get(URI.create("http://localhost:" + port + pathAndQuery))
			.accept(MediaType.TEXT_HTML)
			.header(HttpHeaders.ACCEPT_LANGUAGE, "en")
			.build(), String.class);
	}

	/** Asserts the request ends on the details page of the given owner. */
	private void assertOwnerPage(String pathAndQuery, int ownerId, String fullName) {
		ResponseEntity<String> response = get(pathAndQuery);
		if (response.getStatusCode().is3xxRedirection()) {
			assertThat(response.getHeaders().getLocation()).as(pathAndQuery).isNotNull();
			assertThat(response.getHeaders().getLocation().getPath()).as(pathAndQuery).endsWith("/owners/" + ownerId);
			response = get("/owners/" + ownerId);
		}
		assertThat(response.getStatusCode()).as(pathAndQuery).isEqualTo(HttpStatus.OK);
		assertThat(response.getBody()).as(pathAndQuery).contains(fullName).doesNotContain("has not been found");
	}

	private void assertNotFound(String pathAndQuery) {
		ResponseEntity<String> response = get(pathAndQuery);
		assertThat(response.getStatusCode()).as(pathAndQuery).isEqualTo(HttpStatus.OK);
		assertThat(response.getBody()).as(pathAndQuery).contains("has not been found").contains("search-owner-form");
	}

	@Test
	void findsOwnerByPlainDigits() {
		assertOwnerPage("/owners?telephone=6085551749", 2, "Betty Davis");
	}

	@Test
	void normalizesDashesSpacesParenthesesAndDots() {
		assertOwnerPage("/owners?telephone=608-555-1023", 1, "George Franklin");
		assertOwnerPage("/owners?telephone=(608)%20555%201023", 1, "George Franklin");
		assertOwnerPage("/owners?telephone=608.555.1023", 1, "George Franklin");
	}

	@Test
	void stripsCountryCode() {
		assertOwnerPage("/owners?telephone=%2B1%20608%20555%201023", 1, "George Franklin");
		assertOwnerPage("/owners?telephone=16085551023", 1, "George Franklin");
	}

	@Test
	void unknownNumberShowsNotFoundOnSearchPage() {
		assertNotFound("/owners?telephone=0000000000");
	}

	@Test
	void invalidInputIsNotFoundNotAnError() {
		assertNotFound("/owners?telephone=abc");
		assertNotFound("/owners?telephone=608555102");
	}

	@Test
	void telephoneTakesPrecedenceOverLastName() {
		assertOwnerPage("/owners?lastName=Davis&telephone=608-555-1023", 1, "George Franklin");
	}

	@Test
	void lastNameSearchStillWorks() {
		ResponseEntity<String> response = get("/owners?lastName=Davis");
		assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
		assertThat(response.getBody()).contains("Betty Davis").contains("Harold Davis");
	}

	@Test
	void findFormHasTelephoneField() {
		ResponseEntity<String> response = get("/owners/find");
		assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
		assertThat(response.getBody()).contains("name=\"telephone\"").contains("name=\"lastName\"");
	}

}
