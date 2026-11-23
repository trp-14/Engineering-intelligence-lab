package org.springframework.samples.petclinic.vet;

import static org.assertj.core.api.Assertions.assertThat;

import java.net.URI;
import java.util.Arrays;
import java.util.List;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.restclient.RestTemplateBuilder;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.SpringBootTest.WebEnvironment;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.RequestEntity;
import org.springframework.http.ResponseEntity;

/**
 * Hidden acceptance tests for task B3 (vet specialty filter). Runs against the real H2
 * seed data, so any correct implementation passes regardless of where the filtering is
 * done (controller, repository query, service).
 */
@SpringBootTest(webEnvironment = WebEnvironment.RANDOM_PORT)
class VetSpecialtyFilterHiddenTests {

	private static final List<String> ALL = List.of("Carter", "Leary", "Douglas", "Ortega", "Stevens", "Jenkins");

	@LocalServerPort
	int port;

	@Autowired
	private RestTemplateBuilder builder;

	private ResponseEntity<String> get(String pathAndQuery, MediaType accept) {
		return builder.build()
			.exchange(RequestEntity.get(URI.create("http://localhost:" + port + pathAndQuery)).accept(accept).build(),
					String.class);
	}

	private ResponseEntity<String> json(String pathAndQuery) {
		ResponseEntity<String> response = get(pathAndQuery, MediaType.APPLICATION_JSON);
		assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
		return response;
	}

	private static void assertVets(String body, String... expected) {
		List<String> wanted = Arrays.asList(expected);
		for (String lastName : ALL) {
			assertThat(body.contains("\"lastName\":\"" + lastName + "\"")).as("vet " + lastName + " in " + body)
				.isEqualTo(wanted.contains(lastName));
		}
	}

	@Test
	void filtersBySpecialty() {
		assertVets(json("/vets?specialty=radiology").getBody(), "Leary", "Stevens");
	}

	@Test
	void filterIsCaseInsensitiveAndTrimmed() {
		assertVets(json("/vets?specialty=%20Surgery%20").getBody(), "Douglas", "Ortega");
	}

	@Test
	void vetWithSeveralSpecialtiesMatchesEach() {
		assertVets(json("/vets?specialty=DENTISTRY").getBody(), "Douglas");
	}

	@Test
	void unknownSpecialtyReturnsEmptyList() {
		String body = json("/vets?specialty=cardiology").getBody();
		assertVets(body);
		assertThat(body.replace(" ", "")).contains("\"vetList\":[]");
	}

	@Test
	void noFilterReturnsAllVets() {
		assertVets(json("/vets").getBody(), ALL.toArray(new String[0]));
	}

	@Test
	void blankFilterReturnsAllVets() {
		assertVets(json("/vets?specialty=").getBody(), ALL.toArray(new String[0]));
		assertVets(json("/vets?specialty=%20%20").getBody(), ALL.toArray(new String[0]));
	}

	@Test
	void htmlVetListStillWorks() {
		ResponseEntity<String> response = get("/vets.html", MediaType.TEXT_HTML);
		assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
		assertThat(response.getBody()).contains("id=\"vets\"");
	}

}
